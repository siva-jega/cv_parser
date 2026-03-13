import re
from pathlib import Path
import docx
import subprocess
import os
from markdown2 import Markdown
import mammoth

from resumeparser.skills import get_skills_from_db
from config import app


def process_docx(filename, option, multi=True, uniq_id=""):
    if multi:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], str(uniq_id), filename)

    else:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], filename)
    doc = docx.Document(full_path)
    textarr = []
    resp = {"email": "", "skills": []}
    for p in doc.paragraphs:
        if p.text:
            textarr.append(p.text)
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                if c.text:
                    textarr.append(c.text)
    mail_id = []
    for elm in textarr:
        regex = re.search("([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", elm)
        if regex:
            mail_id = regex.group(1)
            resp["email"] = mail_id
            break
    skills = []
    skill_set = get_skills_from_db()
    skill_ids = []
    for t in textarr:
        line = (
            "%%"
            + str.lower(t)
            .replace('"', " ")
            .replace("'", " ")
            .replace(",", " ")
            .replace("“", " ")
            .replace("”", " ")
            .replace("’", " ")
            .replace("‘", " ")
            .replace("(", " ")
            .replace(")", " ")
            .replace(".", " ")
            .replace("&", " ")
            .replace("•", "")
            + "%%"
        )
        for ss in skill_set:
            lowerskill = str.lower(ss["skill_name"])
            if (
                " " + lowerskill + " " in line
                or "%%" + ss["skill_name"] + " " in line
                or " " + ss["skill_name"] + "%%" in line
            ) and ss["hash_id"] not in skill_ids:
                skill_ids.append(ss["hash_id"])
                skills.append(ss)
                break
    resp["skills"] = list(skills)
    resp["fs"] = Path(full_path).stat().st_size
    if not multi and option == "html":
        with open(full_path, "rb") as docx_file:
            document = mammoth.convert_to_html(docx_file)
            html = document.value
            resp["html_format"] = html
    if multi:
        os.remove(full_path)
    return resp


def process_doc(filename, option, multi=True, uniq_id=""):
    if multi:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], str(uniq_id), filename)

    else:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], filename)
    text = subprocess.Popen(
        [
            "catdoc",
            full_path,
            "-stdout",
        ],
        stdout=subprocess.PIPE,
    )
    res = text.stdout.read().decode("utf-8")
    resp = {"email": "", "skills": []}
    mail_id = []
    regex = re.search("([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", res)
    if regex:
        mail_id = regex.group(1)
        resp["email"] = mail_id
    skills = []
    skill_set = get_skills_from_db()
    skill_ids = []
    for t in res.split("\n"):
        line = (
            "%%"
            + str.lower(t)
            .replace('"', " ")
            .replace("'", " ")
            .replace(",", " ")
            .replace("“", " ")
            .replace("”", " ")
            .replace("’", " ")
            .replace("‘", " ")
            .replace("(", " ")
            .replace(")", " ")
            .replace(".", " ")
            .replace("&", " ")
            .replace("•", "")
            + "%%"
        )
        for ss in skill_set:
            lowerskill = str.lower(ss["skill_name"])
            if (
                " " + lowerskill + " " in line
                or "%%" + ss["skill_name"] + " " in line
                or " " + ss["skill_name"] + "%%" in line
            ) and ss["hash_id"] not in skill_ids:
                skill_ids.append(ss["hash_id"])
                skills.append(ss)
                break
    resp["skills"] = list(skills)
    resp["fs"] = Path(full_path).stat().st_size
    if not multi and option == "html":
        htmlaslines = Markdown().convert(res)
        resp["html_format"] = htmlaslines
    if multi:
        os.remove(full_path)
    return resp

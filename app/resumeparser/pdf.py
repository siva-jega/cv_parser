# from parser.clean import clean_skill
import re
from pathlib import Path
from flask import config
import pdfplumber.pdf, pdfplumber.page
from resumeparser.skills import get_skills_from_db
from config import app
import os
import subprocess


def process_pdf(filename, option, multi=True, uniq_id=""):
    print("process_pdf")
    if multi:
        print(app.config["UPLOAD_FOLDER"])
        # print(Path.joinpath(app.config["UPLOAD_FOLDER"].absolute(), uniq_id, filename))
        full_path = Path.joinpath(
            Path(__file__).absolute().parent.parent.parent,
            "resumes",
            uniq_id,
            filename,
        )

        print(full_path)
    else:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], filename)
    all_page = []
    resp = {}
    with pdfplumber.open(full_path) as pdf:
        for page in pdf.pages:
            page = page.extract_text()
            all_page.append(page)
            emails = re.search("([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", page)
            if emails:
                resp["email"] = emails.group(1)
    all_lines = []
    for i in all_page:
        all_lines.extend(i.split("\n"))
    skills = []
    skill_set = get_skills_from_db()
    skill_ids = []
    print("Print collected skills")
    for t in all_lines:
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
        html = subprocess.Popen(
            [
                "pdftohtml",
                full_path,
                "-stdout",
            ],
            stdout=subprocess.PIPE,
        )
        resp["html_format"] = html.stdout.read().decode("utf-8")
    if multi:
        os.remove(full_path)
    return resp

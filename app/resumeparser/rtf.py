import re
from pathlib import Path
from resumeparser.skills import get_skills_from_db
from config import app
import os
from striprtf.striprtf import rtf_to_text
from markdown2 import Markdown


def process_rtf(filename, option, multi=True, uniq_id=""):
    if multi:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], str(uniq_id), filename)

    else:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], filename)
    text = []
    with open(full_path, "r") as file:
        content = file.read()
        text = rtf_to_text(content)
        resp = {"email": "", "skills": []}
        regex = re.search("([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", text)
        if regex:
            mail_id = regex.group(1)
            resp["email"] = mail_id
        skills = []
        skill_set = get_skills_from_db()
        skill_ids = []
        for l in text.split(" "):
            line = (
                "%%"
                + str.lower(l)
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
        htmlaslines = Markdown().convert(text)
        resp["html_format"] = htmlaslines
    file.close()
    if multi:
        os.remove(full_path)
    return resp
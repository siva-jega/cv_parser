import re
from pathlib import Path
from resumeparser.skills import get_skills_from_db
from config import app
import os
from markdown2 import Markdown
import chardet

# curl -X POST -H 'Authorization: Bearer ..' http://parserapi.itsyourskills.com/upload -F 'file=@/home/siva/Documents/resume type/shivres.docx' | jq .


def process_txt(filename, option, multi=True, uniq_id=""):
    if multi:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], str(uniq_id), filename)

    else:
        full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], filename)
    with open(full_path, "rb") as file:
        b_content = file.read()
        encoder = chardet.detect(b_content)["encoding"]
        content = b_content.decode(encoder)
        mail_id = []
        resp = {"email": "", "skills": []}
        regex = re.search("([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", content)
        if regex:
            mail_id = regex.group(1)
            resp["email"] = mail_id
        skills = []
        skill_set = get_skills_from_db()
        skill_ids = []
        for l in content.split("\n"):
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
            htmlaslines = Markdown().convert(content)
            resp["html_format"] = htmlaslines
        file.close()
        if multi:
            os.remove(full_path)
        return resp
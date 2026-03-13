import sys

from docx import Document
import pymysql
import re
import json
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfpage import PDFPage
from io import BytesIO

# from dotenv import load_dotenv

# load_dotenv()
# from pathlib import Path  # python3 only

# env_path = Path(".") / ".env"
# load_dotenv(dotenv_path=env_path)
# import os

# load db credentials from .env file
# db_user = os.getenv("PYTHON_DB_USER")
# db_password = os.getenv("PYTHON_DB_PASSWORD")
# db_host = os.getenv("PYTHON_DB_HOST")
# db = os.getenv("PYTHON_DB")

# path='C:/Users/IYS/Desktop/'
# filename = '1.docx'

filename = sys.argv[1]
path = sys.argv[2]

cnx = pymysql.connect(
    user="root",
    password="password",
    host="localhost",
    port=3306,
    database="skills",
    use_unicode=True,
    charset="utf8",
)

c = cnx.cursor()


def pdf_to_text(path):
    manager = PDFResourceManager()
    retstr = BytesIO()
    layout = LAParams(all_texts=True)
    device = TextConverter(manager, retstr, laparams=layout)
    filepath = open(path, "rb")
    interpreter = PDFPageInterpreter(manager, device)
    print("Debug 2")
    for page in PDFPage.get_pages(filepath, check_extractable=True):
        print(type(page))
        print(page)
        try:
            interpreter.process_page(page)
        except Exception as e:
            print(e)

    text = retstr.getvalue()
    text = str(text)
    text = re.sub(r"\\n+", ",", text)

    filepath.close()
    device.close()
    retstr.close()
    return text


def document_to_text(filename, file_path):
    if filename[-5:] == ".docx":
        print("Debug")
        document = Document(file_path + filename)
        text_chunks = []
        for paragraph in document.paragraphs:
            text_chunks.append(paragraph.text)

        for table in document.tables:
            try:
                for cell in table.cells:
                    for paragraph in cell.paragraphs:
                        text_chunks.append(paragraph.text)
            except:
                pass
        print(text_chunks)
        return "\n\n".join(text_chunks)
    elif filename[-4:] == ".pdf":
        print("Debug ...")
        return pdf_to_text(file_path + filename)
    elif filename[-4:] == ".txt":
        file = file_path + filename
        text = ""
        with open(file, "r") as f:
            text = f.read()
        f.close()
        return text


# Function to extract Email address from a string using regular expressions
def extract_email_addresses(str2):
    string = " ".join(str2)
    r = re.compile(r"[\w\.-]+@[\w\.-]+")
    str3 = r.findall(string)
    if len(str3) == 1:
        str4 = "".join(str3)
    else:
        str4 = ",".join(str3)

    return str4


c.execute(
    "select hash_id,skill_name,ancestor_names,is_discrete,if(synonym_names is null, '',synonym_names),p_is_discrete from parser_reference_assoc where (skill_name not like '%,%' or synonym_names not like '%,%')"
)
skill_det = c.fetchall()

lookup_skill_list = []
val_det = []

for rows in skill_det:
    skill_id = rows[0]
    skill_name = rows[1]
    syn_name = rows[4]

    if syn_name == "":
        lookup_skill_list.append(skill_name)
    else:
        lookup_skill_list.append(skill_name)
        syn_list = syn_name.split("|")
        for rows in syn_list:
            lookup_skill_list.append(rows)

skills = document_to_text(filename, path)
print(skills)

if skills != "":
    skills = skills.replace("/'", "")
    skills = skills.replace(". net ", ".NET")
    skills = skills.replace(". Net ", ".NET")
    skills = skills.replace(". NET ", ".NET")
    skills = re.sub(r"\|+", ",", skills)
    skills = re.sub(r"\:+", ":", skills)
    skills = re.sub(r"\?+", "?", skills)
    skills = re.sub(r"\.+", ".", skills)
    skills = re.sub(r"\#+", "#", skills)
    skills = re.sub(r"\&+", "&", skills)
    skills = re.sub(r"\*+", "*", skills)
    skills = re.sub(r"\-+", "-", skills)
    skills = re.sub(r"^[0-9]{1}\.\s", "", skills)
    skills = re.sub(r"^[0-9]{1}\)\s", "", skills)
    skills = re.sub(r"^[a-zA-Z]{1}\.\s", "", skills)
    skills = re.sub(r"^[a-zA-Z]{1}\)\s", "", skills)
    skills = skills.replace("'", "")
    skills = skills.replace("&acirc;&euro;&cent; ", ",")
    skills = skills.replace("Ã¯Æ?Â¼", ",")
    skills = skills.replace(".\n", ",")
    skills = skills.replace("\n", ",")
    skills = skills.replace(". ,", ",")
    skills = skills.replace(". ", ",")
    skills = skills.replace(" & ", ",")
    # skills = skills.replace('&',',')
    skills = skills.replace(" &amp ", ",")
    skills = skills.replace(" - ", ",")
    skills = skills.replace("- ", ",")
    skills = skills.replace(" -", ",")
    skills = skills.replace(";", ",")
    skills = skills.replace(":", ":,")
    skills = skills.replace(".,", ",")
    skills = skills.replace("#", ",")
    skills = skills.replace(". -", ",")
    skills = skills.replace("-&gt;", ",")
    skills = skills.replace("â?¢", ",")
    skills = skills.replace(" /", ",")
    skills = skills.replace("/", ",")
    skills = skills.replace("/ ", ",")
    skills = skills.replace("./ ", ",")
    skills = skills.replace("./", ",")
    skills = skills.replace("=>;", ",")
    skills = skills.replace("=>", ",")
    skills = skills.replace("->", ",")
    skills = skills.replace("> ", ",")
    skills = skills.replace(">>", ",")
    skills = skills.replace("? ", ",")
    skills = skills.replace(". ?", ",")
    skills = skills.replace(".?", ",")
    skills = skills.replace(" \?", ",")
    skills = re.sub(r"experience\sin\sthe\sfield\sof\s", ",", skills, flags=re.I)
    skills = re.sub(r"experience\sin\sthe\sarea\sof\s", ",", skills, flags=re.I)
    skills = re.sub(r"experience\sin\sthe", ",", skills, flags=re.I)
    skills = re.sub(r"experience\sin\s", ",", skills, flags=re.I)
    skills = re.sub(r"experienced\sin\s", ",", skills, flags=re.I)
    skills = re.sub(r"experience\son\s", ",", skills, flags=re.I)
    skills = re.sub(r"experience\sof\s", ",", skills, flags=re.I)
    skills = re.sub(r"exp\.\sin\s", ",", skills, flags=re.I)
    skills = re.sub(r"exp\sin\s", ",", skills, flags=re.I)
    skills = re.sub(r"exp\sof\s", ",", skills, flags=re.I)
    skills = re.sub(r"knowledge\sin\s", ",", skills, flags=re.I)
    skills = re.sub(r"\setc\.", ",", skills, flags=re.I)
    skills = re.sub(r"\t", ",", skills)
    skills = re.sub(r"\s[a-zA-Z]{1}\.", ",", skills, flags=re.I)
    skills = re.sub(r"\s[a-zA-Z]{1}\)", ",", skills, flags=re.I)
    skills = re.sub(r"\s\d{1}\)", ",", skills)
    skills = re.sub(r"\s\d{1}\.\s", ",", skills)
    skills = re.sub(r"\s\d{1}\.", ",", skills)
    skills = re.sub(r"\.\s\d{1}\.\s", ",", skills)
    skills = re.sub(r"\.\s\d{1}\.", ",", skills)
    skills = re.sub(r"\.\d{1}\.", ",", skills)
    skills = re.sub(r"\s\d{1}\.\)", ",", skills)
    skills = re.sub(r"\s\d{2}\)", ",", skills)
    skills = re.sub(r"\s\d{2}\.\s", ",", skills)
    skills = re.sub(r"\s\d{2}\.", ",", skills)
    skills = re.sub(r"\.\s\d{2}\.\s", ",", skills)
    skills = re.sub(r"\.\s\d{2}\.", ",", skills)
    skills = re.sub(r"\.\d{2}\.", ",", skills)
    skills = re.sub(r"\s\d{2}\.\)", ",", skills)
    # skills = re.sub(r'[.]\s',',',skills)
    skills = re.sub(r"\|+", ",", skills)
    skills = re.sub(r"\:+", ":", skills)
    skills = re.sub(r"\?+", "?", skills)
    skills = re.sub(r"\.+", ".", skills)
    skills = re.sub(r"^\d\.", "", skills)
    skills = skills.replace(".,", ",")
    skills = skills.replace("(", ",")
    skills = skills.replace(")", ",")
    skills = re.sub(r"\s+", " ", skills)
    skills = skills.replace("•", "")
    skills = skills.replace("&amp", "&")
    skills = skills.replace("Ã?Â¢Ã¢â??Â¬Ã?Â¢", "")
    skills = skills.replace("*", "")
    skills = skills.replace("&amp", "&")
    skills = skills.strip()
    s1 = skills.split(",")

    emails = extract_email_addresses(s1)

    for rows in s1:
        key_val = ()
        s2 = rows.strip()

        if len(rows) >= 3:
            try:
                s2 = s2.replace("-", " ")
                s2 = s2.replace("- ", "")
                s2 = s2.replace(". ", "")
                s2 = s2.replace("'", "")
                s2 = s2.replace("`", "")
                s2 = s2.replace("~", "")
                s2 = s2.replace(" mgmt", "")
                s2 = re.sub(r"\smgmt", "Management", s2, flags=re.I)
                s2 = re.sub(r"\sMgmt", "Management", s2, flags=re.I)
                s2 = re.sub(r"\sMgmt\.", "Management", s2, flags=re.I)
                s2 = s2.strip()

            except:
                pass
            if s2 != "":
                val_det.append(s2)

val_det = [x.lower() for x in val_det]
lookup_skill_list_lower = [x.lower() for x in lookup_skill_list]
# final_list = list(set(lookup_skill_list_lower) & set(val_det))


def getRes(sent, ph):
    sentHash = dict()
    skill_list = []
    # Loop for adding hased sentences to sentHash
    for s in range(1, len(sent) + 1):
        sentHash[s] = set(sent[s - 1].split())

    # For Each Phrase
    for p in range(0, len(ph)):
        # print("Phrase"+str(p + 1)+":")

        # Get the list of Words
        wordList = ph[p].split()
        res = []

        # Then Check in every Sentence
        for s in range(1, len(sentHash) + 1):
            wCount = len(wordList)

            # Every word in the Phrase
            for w in wordList:
                if w in sentHash[s]:
                    wCount -= 1

            # If every word in phrase matches
            if wCount == 0 and len(ph[p]) > 2:
                skill_list.append(ph[p])
                # add Sentence Index to result Array
                res.append(s)
        # if(len(res) != 0):
    return skill_list


def remove_dup(x):
    return list(dict.fromkeys(x))


final_list_1 = remove_dup(getRes(val_det, lookup_skill_list_lower))

sk_list = []

for k in final_list_1:
    id = 0
    for i in skill_det:
        if k.lower() == i[1].lower():
            id = i[0]
            item1 = (
                "{$id$:$"
                + str(id)
                + "$,$skill_name$:$"
                + i[1]
                + "$,$ancestor_name$:$"
                + i[2]
                + "$,$is_discrete$:$"
                + str(i[3])
                + "$,$p_is_discrete$:$"
                + str(i[5])
                + "$}"
            )
            sk_list.append(item1)
        if id == 0 and i[2] != "":
            syn_look_list = i[2].split("|")
            for j in syn_look_list:
                if j.lower() == k.lower():
                    id = i[0]
                    item2 = (
                        "{$id$:$"
                        + str(id)
                        + "$,$skill_name$:$"
                        + i[1]
                        + "$,$ancestor_name$:$"
                        + i[2]
                        + "$,$is_discrete$:$"
                        + str(i[3])
                        + "$,$p_is_discrete$:$"
                        + str(i[5])
                        + "$}"
                    )
                    sk_list.append(item2)

sk_list = remove_dup(sk_list)
js1 = json.dumps(sk_list)
js1 = js1.replace("$", '"')
js1 = js1.replace('"{', "{")
js1 = js1.replace('}"', "}")
js1 = '"skills":' + js1
emails = '"emails":"' + emails + '"'
final_result = "{" + emails + "," + js1 + "}"
# return final_result
print(final_result)

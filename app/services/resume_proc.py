from pathlib import Path
from flask.json import jsonify


from resumeparser.pdf import process_pdf
from resumeparser.docx import process_docx, process_doc
from resumeparser.txt import process_txt
from resumeparser.rtf import process_rtf
from config import app


def process_resume(filename, file, option="", multi=True, uniq_id=""):
    ext = filename.split(".")[-1]
    res = {}
    if ext == "pdf":
        if not multi:
            file.save(Path.joinpath(app.config["UPLOAD_FOLDER"], filename))
        res = process_pdf(filename, option, multi, uniq_id)
        if not multi:
            return jsonify(res), 200
    elif ext == "docx":
        if not multi:
            file.save(Path.joinpath(app.config["UPLOAD_FOLDER"], filename))
        res = process_docx(filename, option, multi, uniq_id)
        if not multi:
            return jsonify(res), 200
    elif ext == "txt":
        if not multi:
            file.save(Path.joinpath(app.config["UPLOAD_FOLDER"], filename))
        res = process_txt(filename, option, multi, uniq_id)
        if not multi:
            return jsonify(res), 200
    elif ext == "doc":
        if not multi:
            file.save(Path.joinpath(app.config["UPLOAD_FOLDER"], filename))
        res = process_doc(filename, option, multi, uniq_id)
        if not multi:
            return jsonify(res), 200
    elif ext == "rtf":
        if not multi:
            file.save(Path.joinpath(app.config["UPLOAD_FOLDER"], filename))
        res = process_rtf(filename, option, multi, uniq_id)
        if not multi:
            return jsonify(res), 200
    else:
        return "Unknown extension found"
    return res, filename, uniq_id
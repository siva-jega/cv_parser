from pathlib import Path

import os
import uuid
from pathlib import Path

from flask import redirect
from flask.json import jsonify

from rq import queue
from werkzeug.utils import secure_filename
from flask_jwt_extended import get_jwt_identity


from resumeparser.zip import extract_zip
from config import app, redis_queue
from services.resume_proc import process_resume

from services.multi_process import process_multi_files


def process(req, option):
    current_user = get_jwt_identity()
    file = req.files["file"]
    filename = secure_filename(file.filename)
    return process_resume(filename, file, multi=False, option=option)


def multi_process(req):
    current_user = get_jwt_identity()
    if "files" not in req.files:
        return redirect(req.url)
    files = req.files.getlist("files")
    file = None
    job_id = uuid.uuid1()
    uniq = uuid.uuid1()
    extract_path = Path.joinpath(app.config["UPLOAD_FOLDER"], f"{uniq}")
    os.mkdir(extract_path)
    multiple_uploads = []
    for file in files:
        filename = secure_filename(file.filename)
        f = os.path.join(extract_path, filename)
        file.save(f)
        if filename.split(".")[-1] == "zip":
            extracted_file_names, uniq_id = extract_zip(f)
            redis_queue.enqueue(
                process_multi_files, extracted_file_names, uniq_id, job_id
            )
        else:
            multiple_uploads.append(f)
    if multiple_uploads:
        redis_queue.enqueue(process_multi_files, multiple_uploads, uniq, job_id)
    return jsonify(job_id), 200
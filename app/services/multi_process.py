from models.user import Resumes
import concurrent.futures
import json
from flask import jsonify


from services.resume_proc import process_resume
from config import db


def process_multi_files(file_list, uniq_id, job_id):
    # print(file_list)
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=8, thread_name_prefix="resume_process"
    ) as executor:
        jobs = []
        batch = 0
        batch_size = 10
        for file in file_list:
            filename = file.split("/")[-1]
            print(filename)
            jobs.append(
                executor.submit(
                    process_resume, filename, file, uniq_id=uniq_id, multi=True
                )
            )
            batch += 1
            if batch == batch_size:
                collect_results(jobs, job_id, len(file_list))
                batch = 0
                jobs = []
        if batch != 0:
            collect_results(jobs, job_id, len(file_list))
    return None


def collect_results(jobs, job_id, totalfiles):
    filename = ""
    file_status = ""
    for future in concurrent.futures.as_completed(jobs):
        try:
            res, filename, uniq_id = future.result()
            ext = filename.split(".")[-1]
            ext2 = filename.split("/")[-1]
            file_status = f"Processed resume for {filename}"
        except Exception as err:
            file_status = f"Failed to process {filename} err msg: {err}"
        else:
            data = Resumes(
                uuid_unique=str(uniq_id),
                job_id=job_id,
                total_files=totalfiles,
                file_name=ext2,
                file_size=res.get("fs", 0),
                file_type=ext,
                emails=res.get("email", ""),
                skills=json.dumps(res["skills"]),
                db_file_status=file_status,
            )
            db.session.add(data)
            db.session.commit()
            db.session.remove()

from pathlib import Path
from config import app
import zipfile
import uuid
import os


def extract_zip(filename):
    full_path = Path.joinpath(app.config["UPLOAD_FOLDER"], filename)
    uniq_id = str(uuid.uuid1())
    extract_path = Path.joinpath(app.config["UPLOAD_FOLDER"], f"{uniq_id}")
    os.mkdir(extract_path)
    with zipfile.ZipFile(full_path, "r") as zip_ref:
        zip_ref.extractall(extract_path)
    all_files = get_all_files(extract_path)
    return all_files, uniq_id


def get_all_files(extract_path):
    collected_file_path = []
    for root, dirs, files in os.walk(extract_path, topdown=False):
        for name in files:
            file_path = os.path.join(root, name)
            collected_file_path.append(file_path)
        for name in dirs:
            file_path = os.path.join(root, name)
            collected_file_path.append(file_path)
    return collected_file_path

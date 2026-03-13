from flask import render_template, request
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
)


from config import HOST, PORT, app

# from config import db
from services import user, resume

# from services import file_status


@app.route("/", methods=["VIEW"])
def welcomepage():
    return "WELCOME PAGE"


@app.route("/user", methods=["POST"])
def add_user():
    return user.add_user(request)


@app.route("/activate", methods=["PUT"])
def activate():
    return user.activate(request)


@app.route("/login", methods=["POST"])
def login():
    return user.login(request)


@app.route("/upload", methods=["GET"])
@jwt_required()
def renderform():
    current_user = get_jwt_identity()
    return render_template("upload.html")


@app.route("/upload", methods=["POST"])
@jwt_required()
def process_upload():
    option = request.form.get("option")
    return resume.process(request, option)


# @app.route("/multi-upload", methods=["GET"])
# @jwt_required
# def upload_form():
#     current_user = get_jwt_identity()
#     return render_template("bulk-upload.html")


# @app.route("/multi-upload", methods=["POST"])
# @jwt_required
# def multi_process():
#     return resume.multi_process(request)


# @app.route("/status/<job_id>", methods=["GET"])
# @jwt_required
# def status(job_id):
#     return file_status.file_status(job_id)


@app.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    return user.refresh()


@app.route("/revoke", methods=["PUT"])
@jwt_required()
def revoke():
    return user.revoke(request)


if __name__ == "__main__":
    app.debug = True
    app.run(host=HOST, port=PORT, debug=True)
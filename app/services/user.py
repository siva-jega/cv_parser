from flask import jsonify
from flask_jwt_extended import (
    create_access_token,
    get_jwt_identity,
    create_refresh_token,
)

from models.user import User
from config import db


def login(req):
    data = req.form
    email = data.get("email", None)
    password = data.get("password", None)
    if not email:
        return jsonify({"msg": "Missing email parameter"}), 400
    if not password:
        return jsonify({"msg": "Missing password parameter"}), 400
    user = User.query.filter_by(email=email, password=password, status="ACTIVE").first()
    if user:
        ret = {
            "access_token": create_access_token(identity=user.email),
            "refresh_token": create_refresh_token(identity=user.email),
        }
        return jsonify(ret), 200

    return jsonify({"msg": "Invalid user name or password"}), 401


def add_user(req):
    data = req.form
    email = data.get("email", None)
    password = data.get("password", None)
    mail = User.query.filter_by(email=email).first()
    if mail:
        return jsonify({"msg": "user already exist"}), 202
    else:
        users = User(email=email, password=password, status="INACTIVE", is_admin=0)
        db.session.add(users)
        db.session.commit()
        db.session.remove()
        return jsonify({"msg": "user created successfully"}), 201


def activate(req):
    data = req.form
    email = data.get("email", None)
    mail = User.query.filter_by(email=email).first()
    if mail:
        db.session.query(User).filter(User.email == email).update({"status": "ACTIVE"})
        db.session.commit()
        db.session.remove()
        return jsonify({"msg": "Access successfuly activated"}), 200
    else:
        return jsonify({"msg": "Invalid mail"}), 401


def refresh():
    current_user = get_jwt_identity()
    ret = {"access_token": create_access_token(identity=current_user)}
    return jsonify(ret), 200


def revoke(req):
    data = req.form
    email = data.get("email", None)
    db.session.query(User).filter(User.email == email).update({"status": "INACTIVE"})
    db.session.commit()
    return jsonify({"msg": "Access successfuly revoked"}), 200

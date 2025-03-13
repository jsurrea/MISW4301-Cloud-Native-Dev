import hashlib
import os
from flask import Blueprint, request, jsonify

from ..commands.process_verification_callback import ProcessVerificationCallback
from ..commands.create_user import CreateUser
from ..commands.reset_database import ResetDatabase
from ..commands.update_user import UpdateUser
from ..commands.gen_token import GenToken
from ..commands.user_info import UserInfo

users_blueprint = Blueprint('users', __name__)

@users_blueprint.route('/users', methods = ['POST'])
def post_user():
    json = request.get_json()
    id, createdAt, verification_response = CreateUser(json.get('username', None), json.get('password', None), json.get('email', None), json.get('dni', None), json.get('fullName', None), json.get('phoneNumber', None)).execute()
    return jsonify({"id": id, "createdAt": createdAt, "verification": verification_response}), 201

@users_blueprint.route('/users/<string:id>', methods = ['PATCH'])
def patch_user(id):
    data = request.get_json()
    UpdateUser(id, data).execute()
    return jsonify({"msg": "el usuario ha sido actualizado"}), 200

@users_blueprint.route('/users/auth', methods = ['POST'])
def token_gen():
    json = request.get_json()
    id, token, expireAt = GenToken(json.get('username', None), json.get('password', None)).execute()
    return jsonify({"id": id, "token": token, "expireAt": expireAt}), 200

@users_blueprint.route('/users/me', methods = ['GET'])
def get_user():
    auth_header = request.headers.get('Authorization', None)
    user_data = UserInfo(auth_header).execute()
    return jsonify(user_data), 200
    
@users_blueprint.route('/users/ping', methods = ['GET'])
def health_check():
    return 'pong', 200

@users_blueprint.route('/users/reset', methods = ['POST'])
def reset_db():
    ResetDatabase().execute()
    return jsonify({"msg": "Todos los datos fueron eliminados"}), 200

@users_blueprint.route('/users/verification-callback', methods=['PATCH'])
def verification_callback():
    data = request.get_json()
    message = ProcessVerificationCallback(data).execute()
    return jsonify({"msg": message}), 200
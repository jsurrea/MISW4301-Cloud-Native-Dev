from flask import Blueprint, request, jsonify
from ..commands.post_info import PostInfo

rf_005_blueprint = Blueprint("rf-005", __name__)

@rf_005_blueprint.route("/rf005/posts/<string:id>", methods = ["GET"])
def get_post(id):
    auth_header = request.headers.get("Authorization", None)
    post = PostInfo(id, auth_header).execute()
    return jsonify(post), 200

@rf_005_blueprint.route('/rf005/ping', methods = ['GET'])
def health_check():
    return 'pong', 200
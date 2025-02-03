from flask import Blueprint, request, jsonify

from ..auth import get_user_id_from_token
from ..commands import CreatePost, GetPosts, GetPost, DeletePost, ResetDatabase


def get_posts_blueprint():
    posts_blueprint = Blueprint("posts", __name__)

    @posts_blueprint.route("/posts", methods=["POST"])
    def create_post():
        auth_header = request.headers.get("Authorization", None)
        userId = get_user_id_from_token(auth_header)

        json = request.get_json()
        post = CreatePost(
            userId,
            json.get("routeId"),
            json.get("expireAt"),
        ).execute()
        return jsonify(post), 201

    @posts_blueprint.route("/posts", methods=["GET"])
    def list_posts():
        auth_header = request.headers.get("Authorization", None)
        userId = get_user_id_from_token(auth_header)

        params = request.args.to_dict()
        if params.get("owner") == "me":
            params["owner"] = userId

        posts = GetPosts(
            params.get("expire"),
            params.get("route"),
            params.get("owner"),
        ).execute()
        return jsonify(posts), 200

    @posts_blueprint.route("/posts/<string:id>", methods=["GET"])
    def get_post(id: str):
        auth_header = request.headers.get("Authorization", None)
        _ = get_user_id_from_token(auth_header)

        post = GetPost(id).execute()
        return jsonify(post), 200

    @posts_blueprint.route("/posts/<string:id>", methods=["DELETE"])
    def delete_post(id: str):
        auth_header = request.headers.get("Authorization", None)
        _ = get_user_id_from_token(auth_header)

        DeletePost(id).execute()
        return jsonify({"msg": "la publicación fue eliminada"}), 200

    @posts_blueprint.route("/posts/reset", methods=["POST"])
    def reset_db():
        ResetDatabase().execute()
        return jsonify({"msg": "Todos los datos fueron eliminados"}), 200

    @posts_blueprint.route("/posts/ping", methods=["GET"])
    def health_check():
        return "pong", 200

    return posts_blueprint

from flask import Blueprint, request, jsonify

from ..commands import GetScores


def get_scores_blueprint():
    scores_blueprint = Blueprint("scores", __name__)

    @scores_blueprint.route("/scores", methods=["POST"])
    def get_scores():
        params = request.get_json()
        scores = GetScores(params).execute()
        return jsonify(scores), 200

    @scores_blueprint.route("/scores/reset", methods=["POST"])
    def reset_db():
        return jsonify({"msg": "Todos los datos fueron eliminados"}), 200

    @scores_blueprint.route("/scores/ping", methods=["GET"])
    def health_check():
        return "pong", 200

    return scores_blueprint

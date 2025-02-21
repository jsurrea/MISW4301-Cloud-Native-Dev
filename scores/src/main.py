from flask import Flask, jsonify
from .errors import ApiError
from .blueprints import get_scores_blueprint

app = Flask(__name__)
app.register_blueprint(get_scores_blueprint())


@app.errorhandler(ApiError)
def handle_exception(err):
    response = {"msg": err.description}
    return jsonify(response), err.code

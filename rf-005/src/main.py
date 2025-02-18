import os
from dotenv import load_dotenv, find_dotenv

os.environ['ENV'] = "development"
env_file = find_dotenv("./.env.development")
load_dotenv(env_file)

from flask import Flask, jsonify
from .errors import ApiError
from .blueprints import rf_005_blueprint


app = Flask(__name__)
app.register_blueprint(rf_005_blueprint)


@app.errorhandler(ApiError)
def handle_exception(err):
    response = {
        "msg": err.description
    }
    return jsonify(response), err.code
import os
from dotenv import load_dotenv, find_dotenv
from flask import Flask, jsonify

os.environ["ENV"] = "development"
env_file = find_dotenv("./.env.development")
load_dotenv(env_file)

from .errors import ApiError  # noqa: E402
from .blueprints import posts_blueprint  # noqa: E402
from .models import Base  # noqa: E402
from .session import engine  # noqa: E402


os.environ["ENV"] = "development"
env_file = find_dotenv("./.env.development")
load_dotenv(env_file)

app = Flask(__name__)
Base.metadata.create_all(engine)
app.register_blueprint(posts_blueprint)


@app.errorhandler(ApiError)
def handle_exception(err):
    response = {"msg": err.description}
    return jsonify(response), err.code

import os
from dotenv import load_dotenv, find_dotenv
from flask import Flask, jsonify

os.environ['ENV'] = 'development'
env_file = find_dotenv('./.env.development')
load_dotenv(env_file)

from .errors import ApiError
from .blueprints import offers_blueprint
from .models import Base
from .session import engine


app = Flask(__name__)
Base.metadata.create_all(engine)
app.register_blueprint(offers_blueprint)

@app.errorhandler(ApiError)
def handle_exception(err):
    response = {
        'msg': err.description
    }
    return jsonify(response), err.code
import os
from dotenv import load_dotenv, find_dotenv

os.environ['ENV'] = 'development'
env_file = find_dotenv('./.env.development')
load_dotenv(env_file)

from flask import Flask, jsonify
from .errors import ApiError
from .blueprints import routes_blueprint
from .models import Base
from .session import engine

app = Flask(__name__)
Base.metadata.create_all(engine)
app.register_blueprint(routes_blueprint)

@app.errorhandler(ApiError)
def handle_exception(err):
    response = {
        'msg': err.description
    }
    return jsonify(response), err.code


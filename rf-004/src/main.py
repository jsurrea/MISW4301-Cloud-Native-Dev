import logging
import os
import sys
from dotenv import load_dotenv, find_dotenv

os.environ['ENV'] = "development"
env_file = find_dotenv("./.env.development")
load_dotenv(env_file)

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from flask import Flask, jsonify
from .errors import ApiError
from .blueprints import rf_004_blueprint

app = Flask(__name__)
app.register_blueprint(rf_004_blueprint)

@app.errorhandler(ApiError)
def handle_exception(err):
    logger.error(f"Error API: {err.description}")  
    response = {
        "msg": err.description
    }
    return jsonify(response), err.code

logger.info("Aplicación Flask de RF-004 iniciada correctamente")


from flask import Flask, jsonify
from .errors import ApiError
from .blueprints import get_credit_cards_blueprint
from .models import Base
from .session import get_engine

app = Flask(__name__)
engine = get_engine()
Base.metadata.create_all(engine)
app.register_blueprint(get_credit_cards_blueprint())


@app.errorhandler(ApiError)
def handle_exception(err):
    response = {"msg": err.description}
    return jsonify(response), err.code

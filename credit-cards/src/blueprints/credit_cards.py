from flask import Blueprint, request, jsonify

from ..auth import get_user_info_from_token, validate_header_for_secret_token
from ..commands import (
    CreateCreditCard,
    ListCreditCards,
    UpdateCreditCardStatus,
    ResetDatabase,
)


def get_credit_cards_blueprint():
    credit_cards_blueprint = Blueprint("credit-cards", __name__)

    @credit_cards_blueprint.route("/credit-cards", methods=["POST"])
    def create_credit_card():
        auth_header = request.headers.get("Authorization", None)
        user = get_user_info_from_token(auth_header)
        userId = user.get("id")
        userEmail = user.get("email")

        json = request.get_json()
        credit_card = CreateCreditCard(
            userId,
            userEmail,
            json.get("cardNumber"),
            json.get("cvv"),
            json.get("expirationDate"),
            json.get("cardHolderName"),
        ).execute()
        return jsonify(credit_card), 201

    @credit_cards_blueprint.route("/credit-cards", methods=["GET"])
    def list_credit_cards():
        auth_header = request.headers.get("Authorization", None)
        user = get_user_info_from_token(auth_header)
        userId = user.get("id")

        credit_cards = ListCreditCards(userId).execute()
        return jsonify(credit_cards), 200

    @credit_cards_blueprint.route("/credit-cards/status", methods=["PATCH"])
    def update_credit_card_status():
        auth_header = request.headers.get("Authorization", None)
        validate_header_for_secret_token(auth_header)

        json = request.get_json().get("data")
        UpdateCreditCardStatus(
            json.get("RUV"),
            json.get("status"),
            json.get("createdAt"),
            json.get("transactionIdentifier"),
        ).execute()
        return jsonify({"msg": "El estado de la tarjeta ha sido actualizado"}), 200

    @credit_cards_blueprint.route("/credit-cards/reset", methods=["POST"])
    def reset_db():
        ResetDatabase().execute()
        return jsonify({"msg": "Todos los datos fueron eliminados"}), 200

    @credit_cards_blueprint.route("/credit-cards/ping", methods=["GET"])
    def health_check():
        return "pong", 200

    return credit_cards_blueprint

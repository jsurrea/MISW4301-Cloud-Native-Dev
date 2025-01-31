from flask import Blueprint, request, jsonify
from offers.src.commands.create_offer import CreateOffer
from offers.src.commands.delete_offer import DeleteOffer
from offers.src.commands.get_offer import GetOffer
from offers.src.commands.get_offers import GetOffers
from ..commands.reset_database import ResetDatabase
from ..auth import get_user_id_from_token

offers_blueprint = Blueprint('offers', __name__)

@offers_blueprint.route('/offers', methods = ['POST'])
def create_offer():
    auth_header = request.headers.get("Authorization", None)
    userId = get_user_id_from_token(auth_header)
    json = request.get_json()
    offer = CreateOffer(
        userId, 
        json.get('postId'), 
        json.get('description'), 
        json.get('size'), 
        json.get('fragile'), 
        json.get('offer')
    ).execute()
    return jsonify(offer), 201


@offers_blueprint.route('/offers', methods = ['GET'])
def filter_offers():
    auth_header = request.headers.get('Authorization', None)
    userId = get_user_id_from_token(auth_header)
    params = request.args.to_dict()
    if params.get("owner") == "me":
        params["owner"] = userId
    offers = GetOffers(
        params.get("post"),
        params.get("owner"),
    ).execute()
    return jsonify(offers), 200

    

@offers_blueprint.route('/offers/<string:id>', methods = ['GET'])
def get_offer(id: str):
    auth_header = request.headers.get('Authorization', None)
    _ = get_user_id_from_token(auth_header)
    offer = GetOffer(id).execute()
    return jsonify(offer), 200


@offers_blueprint.route('/offers/<string:id>', methods = ['DELETE'])
def delete_offer(id: str):
    auth_header = request.headers.get('Authorization', None)
    _ = get_user_id_from_token(auth_header)
    DeleteOffer(id).execute()
    return jsonify({"msg": "la oferta fue eliminada"}), 200   


@offers_blueprint.route('/offers/ping', methods = ['GET'])
def health_check():
    return 'pong', 200

@offers_blueprint.route('/offers/reset', methods = ['POST'])
def reset_db():
    ResetDatabase().execute()
    return jsonify({"msg": "Todos los datos fueron eliminados"}), 200




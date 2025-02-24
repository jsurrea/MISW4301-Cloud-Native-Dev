from flask import Blueprint, request, jsonify
from ..commands.post_operations import CheckPostForOffer, CompensarPostCheck
from ..commands.offer_operations import OfferOperations, CompensarOfferOperations
from ..commands.score_operations import ScoreOperations, CompensarScoreOperations
from ..commands.saga_logger import SagaLogger
from ..errors import ApiError

rf_004_blueprint = Blueprint("rf-004", __name__)


@rf_004_blueprint.route("/rf004/posts/<string:id>/offers", methods=["POST"])
def create_offer_rf004(id):
    """
    RF-004:
    1) El usuario brinda la info de la oferta (description, size, fragile, offer).
    2) Se valida que la publicación (post) con id exista y no haya expirado.
    3) El usuario no puede ofertar en sus propias publicaciones.
    4) Se crea la oferta en el servicio de offers.
    5) Se calcula la utilidad (score) de la oferta y se almacena en el servicio de scores.
    6) Operación transaccional: si algo falla, revertir (rollback) cambios.
    """
    saga_logger = SagaLogger()
    token = request.headers.get("Authorization", None)
    json_body = request.get_json() or {}

    try:
        data_package = {
            "postId": id,
            "description": json_body.get("description"),
            "size": json_body.get("size"),
            "fragile": json_body.get("fragile"),
            "offer": json_body.get("offer")
        }


        # 1) Verificar la publicación (existe, no expirada, no es del mismo usuario)
        check_post_cmd = CheckPostForOffer(post_id=id, token=token)
        post_info = check_post_cmd.execute()

        # Si hubiéramos hecho algún "lock" en la publicación, aquí se registraría la compensación
        # saga_logger.add_compensation(CompensarPostCheck(lock_id=...))

        # 2) Crear la oferta en el microservicio de offers
        offer_cmd = OfferOperations(data_package, token)
        offer_info = offer_cmd.execute()
        if offer_cmd.created_offer_id:
            saga_logger.add_compensation(CompensarOfferOperations(offer_cmd.created_offer_id, token))

        routeId = post_info.get('routeId')
        # 3) Calcular la utilidad (score) de la oferta
        score_cmd = ScoreOperations(routeId, offer_info, json_body.get("offer"), json_body.get("size"), token)
        score_info = score_cmd.execute()
        if score_cmd.computed_score:
            saga_logger.add_compensation(CompensarScoreOperations(offer_cmd.created_offer_id, token))

        # 4) Construir la respuesta final
        response_data = {
            "data": {
                "id": offer_info.get("id"),
                "userId": offer_info.get("userId"),
                "createdAt": offer_info.get("createdAt"),
                "postId": id,
                "score": score_cmd.computed_score,
            },
            "msg": "Offer created successfully"
        }
        return jsonify(response_data), 201

    except ApiError as e:
        # En caso de error, ejecutar compensaciones en orden inverso
        saga_logger.log_error(f"Error en saga RF-004: {e}")
        saga_logger.execute_compensations()
        return jsonify({"msg": str(e.description)}), e.code

@rf_004_blueprint.route("/rf004/ping", methods=["GET"])
def ping():
    return "pong", 200

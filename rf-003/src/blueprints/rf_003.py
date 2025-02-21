from flask import Blueprint, request, jsonify
from ..commands.route_operations import RouteOperations, CompensarRouteOperations
from ..commands.post_operations import PostOperations, CompensarPostOperations
from ..commands.saga_logger import SagaLogger
from ..errors import ApiError

rf_003_blueprint = Blueprint("rf-003", __name__)

@rf_003_blueprint.route("/rf003/posts", methods=["POST"])
def process_create_post():
    # Obtener el cuerpo de la solicitud HTTP en formato JSON
    json_data = request.get_json()
    # Obtener el token de autorización del encabezado
    token = request.headers.get("Authorization", None)

    # Inicializar el SagaLogger para manejar compensaciones
    saga_logger = SagaLogger()

    try:
        # Extraer los datos del JSON para ejecutar comandos de rutas
        data_routes = {
            "flightId": json_data.get("flightId"),
            "sourceAirportCode": json_data.get("origin", {}).get("airportCode"),
            "sourceCountry": json_data.get("origin", {}).get("country"),
            "destinyAirportCode": json_data.get("destiny", {}).get("airportCode"),
            "destinyCountry": json_data.get("destiny", {}).get("country"),
            "bagCost": json_data.get("bagCost"),
            "plannedStartDate": json_data.get("plannedStartDate"),
            "plannedEndDate": json_data.get("plannedEndDate"),
        }

        # Ejecutar las operaciones de rutas
        route_ops = RouteOperations(data_routes, token)
        route_info = route_ops.execute()

        # Registrar compensación si se creó una ruta
        if route_ops.created_route_id:
            saga_logger.add_compensation(CompensarRouteOperations(route_ops.created_route_id, token))

        # Extraer los datos del JSON para ejecutar comandos de publicaciones
        data_posts = {
            "routeId": route_info.get("id"),
            "expireAt": json_data.get("expireAt")
        }

        # Ejecutar las operaciones de publicaciones
        post_ops = PostOperations(data_posts, route_info, token)
        post_info = post_ops.execute()

        # Registrar compensación si se creó una publicación
        if post_ops.created_post_id:
            saga_logger.add_compensation(CompensarPostOperations(post_ops.created_post_id, token))

        # Crear la respuesta solicitada
        rf003_response = {
            "data": {
                "id": post_info.get("id"),
                "userId": post_info.get("userId"),
                "createdAt": post_info.get("createdAt"),
                "expireAt": json_data.get("expireAt"),
                "route": {
                    "id": route_info.get("id"),
                    "createdAt": route_info.get("createdAt"),
                }
            },
            "msg": "Post created successfully"
        }

        # Retornar la respuesta
        return jsonify(rf003_response), 201

    except ApiError as e:
        # Ejecutar compensaciones en caso de error
        saga_logger.log_error(f"Error en la saga: {e}")
        saga_logger.execute_compensations()
        return jsonify({"msg": str(e.description)}), e.code

@rf_003_blueprint.route('/rf003/ping', methods=['GET'])
def health_check():
    return 'pong', 200

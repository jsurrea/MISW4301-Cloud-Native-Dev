from flask import Blueprint, request, jsonify
from ..commands.create_route import CreateRoute
from ..commands.delete_route import DeleteRoute
from ..commands.filter_routes import FilterRoutes
from ..commands.get_route import GetRoute
from ..commands.reset_database import ResetDatabase

routes_blueprint = Blueprint('routes', __name__)

@routes_blueprint.route('/routes', methods=['POST'])
def create_route():
    # Obtener el cuerpo de la solicitud HTTP en formato JSON
    json_data = request.get_json()
    # Obtener el token de autorización del encabezado
    token = request.headers.get("Authorization", None)
    
    # Extraer los datos del JSON para ejecutar el comando
    try:
        route = CreateRoute(
            flightId=json_data.get("flightId"),
            sourceAirportCode=json_data.get("sourceAirportCode"),
            sourceCountry=json_data.get("sourceCountry"),
            destinyAirportCode=json_data.get("destinyAirportCode"),
            destinyCountry=json_data.get("destinyCountry"),
            bagCost=json_data.get("bagCost"),
            plannedStartDate=json_data.get("plannedStartDate"),
            plannedEndDate=json_data.get("plannedEndDate"),
            token=token
        ).execute()

        # Retornar la respuesta
        return jsonify(route), 201
    
    except Exception as e:
        return jsonify({"msg": str(e.description)}), e.code


@routes_blueprint.route('/routes', methods=['GET'])
def filter_routes():
    # Obtener el parámetro del ID del vuelo de la solicitud HTTP
    flight_id = request.args.get("flight", None)
    # Obtener el token de autorización del encabezado
    token = request.headers.get("Authorization", None)

    # Ejecutar el comando para filtrar los trayectos o encontrar todos
    try:
        routes = FilterRoutes(flight_id, token).execute()
        return jsonify(routes), 200
    
    except Exception as e:
        return jsonify({"msg": str(e.description)}), e.code


@routes_blueprint.route('/routes/<string:id>', methods=['GET'])
def get_route(id):
    # Obtener el token de autorización del encabezado
    token = request.headers.get("Authorization", None)

    # Ejecutar el comando para obtener el trayecto
    try:
        route = GetRoute(id, token).execute()
        return jsonify(route), 200
    
    except Exception as e:
        return jsonify({"msg": str(e.description)}), e.code


@routes_blueprint.route('/routes/<string:id>', methods=['DELETE'])
def delete_route(id):
    # Obtener el token de autorización del encabezado
    token = request.headers.get("Authorization", None)

    # Ejecutar el comando para eliminar el trayecto
    try:
        response = DeleteRoute(id, token).execute()
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({"msg": str(e.description)}), e.code


@routes_blueprint.route('/routes/ping', methods=['GET'])
def health_check():
    return "pong", 200


@routes_blueprint.route('/routes/reset', methods=['POST'])
def reset_db():
    # Ejecutar el comando para reiniciar la base de datos
    ResetDatabase().execute()
    return jsonify({"msg": "Todos los datos fueron eliminados"}), 200

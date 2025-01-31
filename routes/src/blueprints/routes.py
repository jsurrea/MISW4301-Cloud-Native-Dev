from flask import Blueprint, request, jsonify
from ..commands.create_route import CreateRoute
from ..commands.delete_route import DeleteRoute
from ..commands.filter_routes import FilterRoutes
from ..commands.get_route import GetRoutes

routes_blueprint = Blueprint('routes', __name__)

@routes_blueprint.route('/routes', methods=['POST'])
def post_route():
    json = request.get_json()
    id, createdAt = CreateRoute(json.get('flightId'), json.get('origin'), json.get('destination'), json.get('duration')).execute()
    return jsonify({"id": id, "createdAt": createdAt}), 201

@routes_blueprint.route('/routes/<string:id>', methods=['DELETE'])
def delete_route(id):
    token = request.headers.get('Authorization', None)
    DeleteRoute(id, token).execute()
    return jsonify({"msg": "el trayecto fue eliminado"}), 200

@routes_blueprint.route('/routes', methods=['GET'])
def filter_routes():
    flight_id = request.args.get('flight', None)
    token = request.headers.get('Authorization', None)
    routes = FilterRoutes(flight_id, token).execute()
    return jsonify(routes), 200

@routes_blueprint.route('/routes/<string:id>', methods=['GET'])
def get_route(id):
    token = request.headers.get('Authorization', None)
    route = GetRoutes(id, token).execute()
    return jsonify(route), 200

@routes_blueprint.route('/routes/ping', methods=['GET'])
def health_check():
    return 'pong', 200

@routes_blueprint.route('/routes/reset', methods=['POST'])
def reset_db():
    ResetDatabase().execute()
    return jsonify({"msg": "Todos los datos fueron eliminados"}), 200
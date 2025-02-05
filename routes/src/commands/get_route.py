from ..models import Route
from ..session import Session
from ..errors import BadRequest, Unauthorized, Forbidden, NotFound
from .base_command import BaseCommand
import requests, re, os

# Extraer la variable de entorno del path de usuarios
users_path = os.environ["USERS_PATH"]

class GetRoute(BaseCommand):
    def __init__(self, route_id, token):
        self.route_id = route_id
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None

    def validate_token(self):
        # Validar que el token esté presente (Error 403)
        if not self.token:
            forbidden = Forbidden()
            forbidden.description = "Token no presente en la solicitud"
            raise forbidden

        # Realizar una solicitud HTTP para validar el token
        response = requests.get(f"{users_path}/users/me", headers={"Authorization": f"Bearer {self.token}"})

        # Manejar errores de autenticación (Error 401)
        if response.status_code == 401:
            unauthorized = Unauthorized()
            unauthorized.description = "Token inválido o vencido"
            raise unauthorized

    def execute(self):
        # Validar el token de autenticación
        self.validate_token()

        # Si el ID no es uuid, lanza un error 400
        if not self.route_id or not re.match(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$', self.route_id):
            bad_request = BadRequest()
            bad_request.description = "El ID proporcionado no es un UUID válido"
            raise bad_request

        session = Session()

        try:
            route = session.query(Route).filter(Route.id == self.route_id).first()
            # Si no encuentra el trayecto, lanzar un error 404
            if not route:
                not_found = NotFound()
                not_found.description = "Trayecto no encontrado con el ID proporcionado"
                raise not_found

            # Devolver el trayecto en un formato serializable
            processed_route = {
                "id": str(route.id),
                "flightId": route.flightId,
                "sourceAirportCode": route.sourceAirportCode,
                "sourceCountry": route.sourceCountry,
                "destinyAirportCode": route.destinyAirportCode,
                "destinyCountry": route.destinyCountry,
                "bagCost": route.bagCost,
                "plannedStartDate": route.plannedStartDate.isoformat(),
                "plannedEndDate": route.plannedEndDate.isoformat(),
                "createdAt": route.createdAt.isoformat()
            }

        finally:
            session.close()

        # Devolver el trayecto procesado
        return processed_route

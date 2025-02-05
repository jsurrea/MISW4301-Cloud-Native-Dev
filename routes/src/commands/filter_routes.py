from ..models import Route
from ..session import Session
from ..errors import BadRequest, Unauthorized, Forbidden
from .base_command import BaseCommand
import requests, os

# Extraer la variable de entorno del path de usuarios
users_path = os.environ["USERS_PATH"]

class FilterRoutes(BaseCommand):
    def __init__(self, flight_id, token):
        self.flight_id = flight_id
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

        session = Session()
        try:
            if self.flight_id is not None:
                # Validar el formato del parámetro de búsqueda (Error 400)
                if self.flight_id=="":
                    bad_request = BadRequest()
                    bad_request.description = "El campo de búsqueda no sigue el formato requerido"
                    raise bad_request
                # Filtrar los trayectos por el ID del vuelo
                routes = session.query(Route).filter(Route.flightId == self.flight_id).all()
            else:
                # Obtener todos los registros de la tabla
                routes = session.query(Route).all()

            # Procesar los trayectos para devolverlas en un formato serializable
            processed_routes = [
                {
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
                for route in routes
            ]

        finally:
            session.close()

        # Devolver los trayectos procesados
        return processed_routes

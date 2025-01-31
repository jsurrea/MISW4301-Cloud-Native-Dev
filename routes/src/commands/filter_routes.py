from .base_command import BaseCommand
from ..models import Route
from ..session import Session
from sqlalchemy.exc import IntegrityError
from ..errors import BadRequest, NotFound, Unauthorized
import requests

class FilterRoutes(BaseCommand):
    def __init__(self, flight_id, token):
        self.flight_id = flight_id
        self.token = token

    def validate_token(self):
        if not self.token:
            raise BadRequest("Token no presente en la solicitud")
        response = requests.get("http://localhost:3000/users/me", headers={"Authorization": f"Bearer {self.token}"})
        if response.status_code == 401:
            raise Unauthorized("Token inválido o expirado")
        elif response.status_code != 200:
            raise Unauthorized("Error al validar el token")

    def execute(self):
        self.validate_token()
        routes = Session.query(Route).filter(Route.flight_id == self.flight_id).all()
        return [route.to_dict() for route in routes]
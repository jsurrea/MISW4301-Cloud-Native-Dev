from .base_command import BaseCommand
from ..models import Route
from ..session import Session
from sqlalchemy.exc import IntegrityError
from ..errors import BadRequest, NotFound, Unauthorized, Forbidden
import requests

class UpdateRoute(BaseCommand):
    def __init__(self, route_id, data, token):
        self.route_id = route_id
        self.data = data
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
        session = Session()
        route = session.query(Route).filter(Route.id == self.route_id).first()
        if not route:
            raise NotFound("Ruta no encontrada")
        for key, value in self.data.items():
            setattr(route, key, value)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise BadRequest("Error al actualizar la ruta")
        finally:
            session.close()
        return route.to_dict()
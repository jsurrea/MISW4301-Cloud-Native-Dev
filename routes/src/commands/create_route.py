from .base_command import BaseCommand
from ..models import Route
from ..session import Session
from sqlalchemy.exc import IntegrityError
from ..errors import BadRequest, PreconditionFailed, Unauthorized, Forbidden
from datetime import datetime
import requests

class CreateRoute(BaseCommand):
    def __init__(self, flightId, sourceAirportCode, sourceCountry, destinationAirportCode, destinationCountry, bagCost, plannedStartDate, plannedEndDate, token):
        self.flightId = flightId
        self.sourceAirportCode = sourceAirportCode
        self.sourceCountry = sourceCountry
        self.destinationAirportCode = destinationAirportCode
        self.destinationCountry = destinationCountry
        self.bagCost = bagCost
        self.plannedStartDate = plannedStartDate
        self.plannedEndDate = plannedEndDate
        self.token = token

    def validate_token(self):
        # En el caso que el token no esté presente en la solicitud.
        if not self.token:
            raise BadRequest("Token no presente en la solicitud")
        
        response = requests.get("http://localhost:3000/users/me", headers={"Authorization": f"Bearer {self.token}"})

        if response.status_code == 401:
            raise Unauthorized("Token inválido")
        elif response.status_code == 403:
            raise Forbidden("Acceso prohibido")
        elif response.status_code != 200:
            raise Unauthorized("Error al validar el token")


    def execute(self):
        # Verificar el token en el header
        self.validate_token()

        # En el caso que alguno de los campos no esté presente en la solicitud.
        if not self.flightId or not self.sourceAirportCode or not self.sourceCountry or not self.destinationAirportCode or not self.destinationCountry or not self.bagCost or not self.plannedStartDate or not self.plannedEndDate:
            raise BadRequest("Hacen falta campos en la petición")

        # En el caso que el flightId ya existe.
        if Session.query(Route).filter(Route.flightId == self.flightId).first():
            raise PreconditionFailed("El flightId ya existe")

        # Convertir las fechas a formato ISO yyyy-mm-ddThh:mm:ss
        plannedStartDate = datetime.strptime(self.plannedStartDate, '%Y-%m-%dT%H:%M:%S') if isinstance(self.plannedStartDate, str) else self.plannedStartDate
        plannedEndDate = datetime.strptime(self.plannedEndDate, '%Y-%m-%dT%H:%M:%S') if isinstance(self.plannedEndDate, str) else self.plannedEndDate
        # Llevar a GMT 0
        self.plannedStartDate = plannedStartDate.replace(tzinfo=None) - plannedStartDate.utcoffset()
        self.plannedEndDate = plannedEndDate.replace(tzinfo=None) - plannedEndDate.utcoffset()

        # En el caso que la fecha de inicio y fin del trayecto no sean válidas; fechas en el pasado o no consecutivas
        if self.plannedStartDate > self.plannedEndDate or self.plannedStartDate < datetime.utcnow() or self.plannedEndDate < datetime.utcnow():
            raise PreconditionFailed("Las fechas del trayecto no son válidas")

        # Se crea exitosamente
        route = Route(
            flightId=self.flightId,
            sourceAirportCode=self.sourceAirportCode,
            sourceCountry=self.sourceCountry,
            destinationAirportCode=self.destinationAirportCode,
            destinationCountry=self.destinationCountry,
            bagCost=self.bagCost,
            plannedStartDate=self.plannedStartDate.strftime('%Y-%m-%dT%H:%M:%S'),
            plannedEndDate=self.plannedEndDate.strftime('%Y-%m-%dT%H:%M:%S')
        )

        session = Session()

        try:
            session.add(route)
            session.commit()
        except IntegrityError as e:
            session.rollback()
            session.close()
            raise PreconditionFailed("No se pudo crear la ruta debido a un error de integridad en la base de datos.")

        session.close()

        return {"id": route.id, "createdAt": route.createdAt}
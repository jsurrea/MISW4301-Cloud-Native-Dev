from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
from ..models import Route
from ..session import Session
from ..errors import BadRequest, PreconditionFailed, Unauthorized, Forbidden
from .base_command import BaseCommand
import requests, re, os

# Expresión regular para las fechas en formato yyyy-mm-ddTHH:MM:SS
regex_iso_fechas = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$"
# Extraer la variable de entorno del path de usuarios
users_path = os.environ["USERS_PATH"]

class CreateRoute(BaseCommand):
    def __init__(self, flightId, sourceAirportCode, sourceCountry, destinyAirportCode, destinyCountry, bagCost, plannedStartDate, plannedEndDate, token):
        self.flightId = flightId
        self.sourceAirportCode = sourceAirportCode
        self.sourceCountry = sourceCountry
        self.destinyAirportCode = destinyAirportCode
        self.destinyCountry = destinyCountry
        self.bagCost = bagCost
        self.plannedStartDate = plannedStartDate
        self.plannedEndDate = plannedEndDate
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

        fields = [self.flightId, self.sourceAirportCode, self.sourceCountry, self.destinyAirportCode, self.destinyCountry, self.bagCost, self.plannedStartDate, self.plannedEndDate]
        # Validar que todos los campos obligatorios estén presentes (Error 400)
        if None in fields:
            bad_request = BadRequest()
            bad_request.description = "Faltan campos obligatorios en la solicitud"
            raise bad_request

        # Verificar que las fechas tengan el formato correcto
        if not re.match(regex_iso_fechas, self.plannedStartDate) or not re.match(regex_iso_fechas, self.plannedEndDate):
            precondition_failed_dates = PreconditionFailed()
            precondition_failed_dates.description = "Formato de fecha inválido"
            raise precondition_failed_dates

        start = None
        end = None
        # Convertir plannedStartDate y plannedEndDate a objetos datetime
        if self.plannedStartDate is not None:
            start = datetime.fromisoformat(self.plannedStartDate.rstrip("Z")).date()
        if self.plannedEndDate is not None:
            end = datetime.fromisoformat(self.plannedEndDate.rstrip("Z")).date()

        # Obtener la fecha y hora actual en GMT0
        current_time = datetime.now(timezone.utc).date()

        # Validar las fechas
        if start >= end or start < current_time:
            precondition_failed_dates = PreconditionFailed()
            precondition_failed_dates.description = "Las fechas del trayecto no son válidas"
            raise precondition_failed_dates

        # Crear el trayecto en la base de datos
        route = Route(
            flightId=self.flightId,
            sourceAirportCode=self.sourceAirportCode,
            sourceCountry=self.sourceCountry,
            destinyAirportCode=self.destinyAirportCode,
            destinyCountry=self.destinyCountry,
            bagCost=self.bagCost,
            plannedStartDate=start,
            plannedEndDate=end
        )
        
        session = Session()

        try:
            session.add(route)
            session.commit()
            session.refresh(route)
        except IntegrityError:
            session.rollback()
            precondition_failed_id = PreconditionFailed()
            precondition_failed_id.description = "El flightId ya existe en la base de datos"
            raise precondition_failed_id
        finally:
            session.close()
        
        # Devolver los datos del trayecto creado
        return {
            "id": str(route.id),
            "createdAt": str(route.createdAt.isoformat(timespec='seconds'))
        }
        
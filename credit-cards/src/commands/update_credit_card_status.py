from .base_command import BaseCommand
from ..errors import BadRequest, NotFound
from ..session import get_session
from ..models import CreditCard
from datetime import datetime, timezone
import requests
import os

EMAIL_PATH = os.getenv("EMAIL_PATH")
SECRET_TOKEN = os.getenv("SECRET_TOKEN")


class UpdateCreditCardStatus(BaseCommand):
    def __init__(self, ruv: str, status: str, created_at: str, transaction_id: str):
        self.ruv = ruv
        self.status = status
        self.created_at = created_at
        self.transaction_id = transaction_id

    def execute(self):
        if not all([self.ruv, self.status, self.created_at, self.transaction_id]):
            raise BadRequest()

        if self.status not in ["APROBADA", "RECHAZADA"]:
            raise BadRequest("Estado inválido")

        session = get_session()
        credit_card = session.query(CreditCard).filter_by(ruv=self.ruv).first()

        if not credit_card:
            session.close()
            raise NotFound("Tarjeta no encontrada")

        # Actualizar el estado de la tarjeta y la fecha de actualización
        if credit_card.status == self.status:
            session.close()
            return {
                "message": "El estado de la tarjeta ya está actualizado, no se realizaron cambios"
            }

        credit_card.status = self.status
        credit_card.updatedAt = datetime.now(timezone.utc)

        session.commit()

        # Enviar notificación por correo
        email_payload = {
            "to": credit_card.userEmail, 
            "from": "n.rincon4@uniandes.edu.co",
            "subject": "Actualización del estado de tu tarjeta",
            "body": f"""
                Hola,

                El estado de tu tarjeta ha sido actualizado a: {self.status}

                Detalles:
                - Últimos 4 dígitos: {credit_card.lastFourDigits}
                - Emisor: {credit_card.issuer}
                - Fecha de actualización: {credit_card.updatedAt.isoformat()}
                - RUV: {credit_card.ruv}

                Gracias por usar nuestra plataforma.
            """,
        }

        headers = {"Authorization": f"Bearer {SECRET_TOKEN}"}
        requests.post(EMAIL_PATH, json=email_payload, headers=headers)

        session.close()
        return {"message": "Estado de la tarjeta actualizado y notificación enviada"}

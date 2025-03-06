import logging
from .base_command import BaseCommand
import requests
import uuid
import os
from ..errors import ApiError



WEBHOOK_URL = os.getenv("USER_WEBHOOK_URL")  # URL pública para recibir el callback
PROVIDER_URL = os.getenv("VERIFICATION_PROVIDER_URL") 
SECRET_TOKEN = os.getenv('SECRET_TOKEN')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SendVerificationRequest(BaseCommand):
    def __init__(self, user):
        self.user = user

    def execute(self):
        transactionIdentifier = str(uuid.uuid4())
        userIdentifier = str(self.user.id)

        payload = {
            "user": {
                "email": self.user.email,
                "dni": self.user.dni,
                "fullName": self.user.fullName,
                "phone": self.user.phoneNumber
            },
            "transactionIdentifier": transactionIdentifier,
            "userIdentifier": userIdentifier,
            "userWebhook": WEBHOOK_URL
        }
        headers = {
            "Authorization": f"Bearer {SECRET_TOKEN}",
            "Content-Type": "application/json"
        }
        logger.info(PROVIDER_URL)
        logger.info(payload)
        logger.info(headers)
        response = requests.post(PROVIDER_URL, json=payload, headers=headers)
        if response.status_code != 201:
            raise ApiError("Error al crear solicitud de verificación")
        return response.json() 

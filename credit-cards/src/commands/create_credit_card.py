from google.cloud import tasks_v2
from .base_command import BaseCommand
from ..errors import BadRequest, PreconditionFailed, Conflict
from ..session import get_session
from ..models import CreditCard
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
import requests
import uuid
import os
import json

TRUE_NATIVE_PATH = os.getenv("TRUE_NATIVE_PATH")
SECRET_TOKEN = os.getenv("SECRET_TOKEN")
CREDIT_CARDS_PATH = os.getenv("CREDIT_CARDS_PATH")

client = tasks_v2.CloudTasksClient()


class CreateCreditCard(BaseCommand):
    def __init__(
        self,
        userId: str,
        userEmail: str,
        cardNumber: str,
        cvv: str,
        expirationDate: str,
        cardHolderName: str,
    ):
        self.userId = userId
        self.userEmail = userEmail
        self.cardNumber = cardNumber
        self.cvv = cvv
        self.expirationDate = expirationDate
        self.cardHolderName = cardHolderName

    def execute(self):
        if not all(
            [
                self.userId,
                self.userEmail,
                self.cardNumber,
                self.cvv,
                self.expirationDate,
                self.cardHolderName,
            ]
        ):
            raise BadRequest()

        try:
            expire_at_datetime = datetime.strptime(self.expirationDate, "%y/%m")
            expire_at_datetime = expire_at_datetime.replace(day=1)
            if expire_at_datetime.tzinfo is None:
                expire_at_datetime = expire_at_datetime.replace(tzinfo=timezone.utc)
        except ValueError:
            raise BadRequest()

        if expire_at_datetime <= datetime.now(timezone.utc):
            raise PreconditionFailed("La fecha de expiración no es válida")

        last_four_digits = self.cardNumber[-4:]
        transaction_id = str(uuid.uuid4())

        # Petición asíncrona a TrueNative para la verificación de la tarjeta
        verification_payload = {
            "card": {
                "cardNumber": self.cardNumber,
                "cvv": self.cvv,
                "expirationDate": self.expirationDate,
                "cardHolderName": self.cardHolderName,
            },
            "transactionIdentifier": transaction_id,
        }

        headers = {"Authorization": f"Bearer {SECRET_TOKEN}"}
        response = requests.post(
            f"{TRUE_NATIVE_PATH}/native/cards",
            json=verification_payload,
            headers=headers,
        )

        if response.status_code == 409:
            raise Conflict("La tarjeta está en proceso de verificación")

        elif response.status_code != 201:
            raise PreconditionFailed("La tarjeta no pudo ser verificada")

        data = response.json()

        session = get_session()
        credit_card = CreditCard(
            data.get("token"),
            self.userId,
            self.userEmail,
            last_four_digits,
            data.get("RUV"),
            data.get("issuer"),
            "POR_VERIFICAR",
        )

        try:
            session.add(credit_card)
            session.commit()
        except IntegrityError as e:
            session.rollback()
            session.close()
            raise Conflict("La tarjeta ya existe: " + str(e))

        # Iniciar polling para la verificación de la tarjeta
        parent = client.queue_path(
            "s202511-proyecto-grupo2", "us-central1", "cola-polling"
        )
        polling_payload = {
            "webhook": {
                "method": "PATCH",
                "url": f"{CREDIT_CARDS_PATH}/status",
                "successCode": 200,
                "headers": headers,
            },
            "objective": {
                "method": "GET",
                "url": f"{TRUE_NATIVE_PATH}/native/cards/{data.get('RUV')}",
                "waitCode": 202,
                "doneCode": 200,
                "headers": headers,
            },
        }
        task = {
            "http_request": {
                "http_method": tasks_v2.HttpMethod.POST,
                "url": "https://us-central1-s202511-proyecto-grupo2.cloudfunctions.net/polling-function",
                "headers": {"Content-Type": "application/json", **headers},
                "body": json.dumps(polling_payload).encode(),
            }
        }

        response = client.create_task(request={"parent": parent, "task": task})

        return {
            "id": credit_card.id,
            "userId": credit_card.userId,
            "createdAt": credit_card.createdAt.isoformat(),
        }

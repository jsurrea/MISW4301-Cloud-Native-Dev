import requests
from ..session import Session
from ..models import User, StatusEnum
import os
import hashlib
from datetime import datetime
from pytz import timezone
from ..errors import BadRequest, NotFound


EMAIL_PATH = os.getenv("EMAIL_PATH")
SECRET_TOKEN = os.getenv("SECRET_TOKEN")

class ProcessVerificationCallback:
    def __init__(self, data):
        self.data = data

    def execute(self):
        # Validar campos requeridos
        required_fields = ["RUV", "userIdentifier", "createdAt", "status", "score", "verifyToken"]
        for field in required_fields:
            if field not in self.data:
                raise BadRequest(f"Campo {field} requerido")

        # Validar el verifyToken utilizando SHA256
        token_str = f"{SECRET_TOKEN}:{self.data['RUV']}:{self.data['score']}"
        sha_token = hashlib.sha256(token_str.encode()).hexdigest()
        if sha_token != self.data["verifyToken"]:
            raise BadRequest("Token de verificación inválido")

        session = Session()
        user = session.query(User).get(self.data["userIdentifier"])
        if not user:
            session.close()
            raise NotFound("Usuario no encontrado")

        # Actualizar el estado del usuario según el puntaje recibido
        user.status = StatusEnum[self.data["status"]]
        utc = timezone('UTC')
        user.updatedAt = datetime.now(utc)
        session.commit()
        
    
        # Notificar al usuario vía correo electrónico
        email_payload = {
            "to": user.email,
            "from": "n.rincon4@uniandes.edu.co",
            "subject": "Resultado de verificación de identidad",
            "body": f"""
                Estimado {user.fullName or user.username},
                Su proceso de verificación ha finalizado con el estado: {self.data['status']}.
                - RUV: {self.data['RUV']}
                - Score: {self.data['score']}
                - Fecha de actualización: {user.updatedAt.isoformat()}
                Datos utilizados para la verificación:
                - Email: {user.email}
                - DNI: {user.dni}
                - Nombre Completo: {user.fullName}
                - Teléfono: {user.phoneNumber}
                
                Gracias por usar nuestra plataforma.
            """,
        }

        headers = {"Authorization": f"Bearer {SECRET_TOKEN}"}
        requests.post(EMAIL_PATH, json=email_payload, headers=headers)
        session.close()
        return "Usuario actualizado correctamente y notificación enviada"

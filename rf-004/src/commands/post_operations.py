import os
import requests
from datetime import datetime, timezone
from ..errors import BadRequest, PreconditionFailed, Forbidden, Unauthorized, NotFound
from .base_command import BaseCommand

users_path = os.environ["USERS_PATH"]
posts_path = os.environ["POSTS_PATH"]

class CheckPostForOffer(BaseCommand):
    def __init__(self, post_id, token):
        self.post_id = post_id
        self.token = token[7:] if token and token.startswith("Bearer ") else None

    def validate_token(self):
        if not self.token:
            f = Forbidden()
            f.description = "No se encontró token en la solicitud (RF-004)."
            raise f
        # Validar token con /users/me 
        resp = requests.get(f"{users_path}/users/me", headers={"Authorization": f"Bearer {self.token}"})
        if resp.status_code == 401:
            u = Unauthorized()
            u.description = "Token inválido o vencido (RF-004)."
            raise u
        if resp.status_code != 200:
            u = Unauthorized()
            u.description = "Error verificando el token en /users/me (RF-004)."
            raise u
        # Guardar userId actual
        self.current_user_id = resp.json().get("id")

    def execute(self):
        self.validate_token()
        # Llamar al microservicio de posts
        url = f"{posts_path}/posts/{self.post_id}"
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = requests.get(url, headers=headers)

        if resp.status_code == 404:
            nf = NotFound()
            nf.description = "La publicación no existe (RF-004)."
            raise nf
        elif resp.status_code != 200:
            # Cualquier otro error no estándar
            b = BadRequest()
            b.description = "Error al consultar la publicación (RF-004)."
            raise b

        post_info = resp.json()
        # Validar expiración
        expire_str = post_info.get("expireAt")
        if not expire_str:
            pf = PreconditionFailed()
            pf.description = "La publicación no tiene fecha de expiración (RF-004)."
            raise pf

        expire_dt = datetime.fromisoformat(expire_str.rstrip("Z")).replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        if expire_dt <= now:
            pf = PreconditionFailed()
            pf.description = "La publicación ya expiró (RF-004)."
            raise pf

        # Validar que no sea la misma persona
        post_owner = post_info.get("userId")
        if post_owner == self.current_user_id:
            pf = PreconditionFailed()
            pf.description = "No puedes ofertar en tu propia publicación (RF-004)."
            raise pf

        return post_info

class CompensarPostCheck(BaseCommand):
    """
    Si hubiera un 'lock' o algo similar en la publicación, se revertiría aquí.
    En este ejemplo, no hacemos nada.
    """
    def execute(self):
        pass

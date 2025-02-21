from .base_command import BaseCommand
import os
import requests
from datetime import datetime, timezone
from ..errors import BadRequest, PreconditionFailed

# Extraer la variable de entorno de path de los componentes con los que interactúa
users_path = os.environ["USERS_PATH"]
posts_path = os.environ["POSTS_PATH"]

class PostOperations(BaseCommand):
    def __init__(self, data_posts, route, token):
        # Recibe un JSON con datos y un token de autorización
        self.data_posts = data_posts
        self.route = route
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None
        self.created_post_id = None  # Para almacenar el ID de la publicación creada

    def execute(self):
        # Inicializar los campos que compondrán la petición HTTP a los otros Microservicios
        path = posts_path
        url = f"{path}/posts"
        headers = { "Authorization": f"Bearer {self.token}" }
        data = self.data_posts
        error = BadRequest()

        # PASO 1) Corroborar que no haya una publicación con el mismo RouteId
        existing_post = requests.get(f"{url}?route={self.route.get('id')}", headers=headers)
        if existing_post.status_code == 200 and existing_post.json():
            pf = PreconditionFailed()
            pf.description = "El usuario ya tiene una publicación para la misma fecha"
            raise pf
        
        # PASO 2) Corroborar que la fecha de expiración sea posterior a la fecha actual y anterior o igual a la fecha de inicio de viaje
        expire_at = datetime.fromisoformat(data.get("expireAt").rstrip("Z")).date()
        planned_start_date = datetime.fromisoformat(self.route.get("plannedStartDate").rstrip("Z")).date()
        now = datetime.now(timezone.utc).date()

        if expire_at <= now or expire_at > planned_start_date:
            pf = PreconditionFailed()
            pf.description = "La fecha expiración no es válida"
            raise pf

        # PASO 3) Crear la publicación
        post_response = requests.post(url, json=data, headers=headers)

        if post_response.status_code != 201:
            raise error

        self.created_post_id = post_response.json().get("id")
        return post_response.json()

class CompensarPostOperations(BaseCommand):
    def __init__(self, post_id, token):
        self.post_id = post_id
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None

    def execute(self):
        """Compensación: Elimina la publicación creada."""
        url = f"{posts_path}/posts/{self.post_id}"
        headers = { "Authorization": f"Bearer {self.token}" }
        response = requests.delete(url, headers=headers)

        if response.status_code != 204:
            error_compensacion = BadRequest()
            error_compensacion.description = "Error en la compensación"
            raise error_compensacion
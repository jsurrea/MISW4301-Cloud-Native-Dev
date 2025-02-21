from .base_command import BaseCommand
import os
import requests
from ..errors import BadRequest, Forbidden, Unauthorized, PreconditionFailed

# Extraer la variable de entorno de path de los componentes con los que interactúa
users_path = os.environ["USERS_PATH"]
routes_path = os.environ["ROUTES_PATH"]

class RouteOperations(BaseCommand):
    def __init__(self, data_routes, token):
        # Recibe un JSON con datos y un token de autorización
        self.data_routes = data_routes
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None
        self.created_route_id = None  # Para almacenar el ID de la ruta creada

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

        # Inicializar los campos que compondrán la petición HTTP a los otros Microservicios
        path = routes_path
        url = f"{path}/routes"
        headers = { "Authorization": f"Bearer {self.token}" }
        data = self.data_routes
        error = BadRequest()

        # PASO 1) Verificar si la ruta existe
        existing_route = requests.get(f"{url}?flight={data.get('flightId')}", headers=headers)
        # Por como funcionan los endpoints, sólo una ruta tendrá el flightId suministrado
        if existing_route.status_code == 200 and len(existing_route.json()) == 1:
            route = existing_route.json()[0]
        else:
            route = None
        
        # PASO 2) Crear la ruta si no existe
        if not route:
            response = requests.post(url, json=data, headers=headers)

            if response.status_code != 201:
                if response.status_code == 412:
                    pf = PreconditionFailed()
                    pf.description = "Las fechas del trayecto no son válidas"
                    raise pf
                if response.status_code == 400:
                    error.description = "Algunos campos faltan o no tienen el formato adecuado"
                    raise error

            self.created_route_id = response.json().get("id")
            data["id"] = self.created_route_id
            data["createdAt"] = response.json().get("createdAt")
            return data
        else:
            return route

class CompensarRouteOperations(BaseCommand):
    def __init__(self, route_id, token):
        self.route_id = route_id
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None

    def execute(self):
        """Compensación: Elimina la ruta creada."""
        url = f"{routes_path}/routes/{self.route_id}"
        headers = { "Authorization": f"Bearer {self.token}" }
        response = requests.delete(url, headers=headers)

        if response.status_code != 204:
            error_compensacion = BadRequest()
            error_compensacion.description = "Error en la compensación"
            raise error_compensacion
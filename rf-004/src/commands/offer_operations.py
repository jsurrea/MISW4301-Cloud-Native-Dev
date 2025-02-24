import os
import requests
from ..errors import BadRequest
from .base_command import BaseCommand

offers_path = os.environ["OFFERS_PATH"]

class OfferOperations(BaseCommand):
    def __init__(self, data_package, token):
        self.data_package = data_package
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None
        self.created_offer_id = None

    def execute(self):
        """
        Llama al microservicio /offers para crear la oferta.
        Espera un 201 y un JSON con la info de la oferta.
        """
        headers = {"Authorization": f"Bearer {self.token}"}


        # Validar que todos los campos existan
        required_fields = ["postId", "description", "size", "fragile", "offer"]
        for field in required_fields:
            if self.data_package.get(field) is None:
                b = BadRequest()
                b.description = f"Falta el campo '{field}' (RF-004)."
                raise b

        # Llamar al microservicio
        url = f"{offers_path}/offers"
        resp = requests.post(url, json=self.data_package, headers=headers)
        if resp.status_code != 201:
            b = BadRequest()
            b.description = "Error al crear la oferta en /offers (RF-004)."
            raise b

        offer_info = resp.json()
        self.created_offer_id = offer_info.get("id")
        return offer_info

class CompensarOfferOperations(BaseCommand):
    """
    Elimina la oferta creada si hubo un error posterior en la saga.
    """
    def __init__(self, offer_id, token):
        self.offer_id = offer_id
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None

    def execute(self):
        if not self.offer_id:
            return
        url = f"{offers_path}/offers/{self.offer_id}"
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = requests.delete(url, headers=headers)
        # Esperamos un 200 o 204 si se elimina
        if resp.status_code != 200:
            b = BadRequest()
            b.description = "Error en la compensación de la oferta (RF-004)."
            raise b

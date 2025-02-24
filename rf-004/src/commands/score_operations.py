import os
import requests
from ..errors import BadRequest
from .base_command import BaseCommand

routes_path = os.environ["ROUTES_PATH"]
scores_path = os.environ["SCORES_PATH"]

class ScoreOperations(BaseCommand):
    def __init__(self, routeId, offer_info, offer, size, token):
        self.routeId = routeId
        self.offer_info = offer_info
        self.offer = offer
        self.size = size
        self.token = token[7:] if token!=None and token[0:6]=="Bearer" and len(token)>7 else None
        self.computed_score = None

    def execute(self):
        """
        Llama a /routes/routeId para obtener el bagCost, luego llama a /scores para calcular la utilidad (score) y guardarla en la base de datos de scores.
        Retorna un dict con { "score": ... }
        """
        url = f"{routes_path}/routes/{self.routeId}"
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = requests.get(url, headers=headers)
        if resp.status_code != 200:
            b = BadRequest()
            b.description = "Error al obtener el trayecto."
            raise b
        
        data = resp.json()
        bagCost = data.get("bagCost")

        url = f"{scores_path}/scores"
        headers = {"Authorization": f"Bearer {self.token}"}

        payload = [
            {
            "offerId": self.offer_info.get("id"),
            "offer": self.offer,
            "size": self.size,
            "bagCost": bagCost
            }
        ]

        resp = requests.post(url, json=payload, headers=headers)
        if resp.status_code != 200:
            b = BadRequest()
            b.description = "Error al calcular la utilidad (score) de la oferta (RF-004)."
            raise b

        data = resp.json()
        self.computed_score = data[0].get("score")
        return data

class CompensarScoreOperations(BaseCommand):
    """
    Si el servicio de scores guardó algo que deba revertirse, se haría aquí.
    """
    def __init__(self, offer_id, token):
        self.offer_id = offer_id
        self.token = token

    def execute(self):
        pass

from .base_command import BaseCommand
import os
import requests
from ..errors import NotFound, Unauthorized

class GetOperation(BaseCommand):

    def __init__(self, type_op, user_id = None, post_id = None, route_id = None, offers = None, bagCost = None, bearer = None):
        self.user_id = user_id
        self.post_id = post_id
        self.route_id = route_id
        self.offers = offers
        self.bagCost = bagCost
        self.bearer = bearer
        self.type_op = type_op

    def execute(self):
        path = None
        url = None
        data = None
        error = NotFound()

        if self.type_op == "check_user":
            path = os.environ["USERS_PATH"]
            url = f"{path}/users/me"
            error = Unauthorized()
            
        elif self.type_op == "get_offers":
            path = os.environ["OFFERS_PATH"]
            url = f"{path}/offers?post={self.post_id}"
            error.description = "Error consiguiendo las ofertas"

        elif self.type_op == "get_post":
            path = os.environ["POSTS_PATH"]
            url = f"{path}/posts/{self.post_id}"
            error.description = "Error consiguiendo el post"

        elif self.type_op == "get_route":
            path = os.environ["ROUTES_PATH"]
            url = f"{path}/routes/{self.route_id}"
            error.description = "Error consiguiendo el trayecto"

        elif self.type_op == "get_scores":
            path = os.environ["SCORES_PATH"]
            url = f"{path}/scores"
            data = [ {
                "offerId": self.offers[i].get("id"),
                "offer": self.offers[i].get("offer"),
                "size": self.offers[i].get("size"),
                "bagCost": self.bagCost
            } for i in range(len(self.offers))]
            error.description = "Error consiguiendo los scores"

        headers = {}
        response = None
        if not self.type_op == "get_scores":
            headers = { "Authorization": self.bearer }
            response = requests.get(url, headers = headers)
        else:
            response = requests.post(url, json = data)

        if response.status_code != 200:
            raise error
        
        return response.json()

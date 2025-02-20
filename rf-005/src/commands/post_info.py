from .base_command import BaseCommand
from ..errors import Unauthorized, Forbidden
from .get_operation import GetOperation

class PostInfo(BaseCommand):

    def __init__(self, post_id, bearer):
        self.post_id = post_id
        self.bearer = bearer

    def execute(self):
        
        if not self.bearer or not self.bearer.startswith("Bearer "):
            raise Unauthorized()
        
        user_id = GetOperation(type_op = "check_user", bearer = self.bearer).execute().get("id")

        post = GetOperation(type_op = "get_post", post_id = self.post_id, user_id = user_id, bearer = self.bearer).execute()

        if post.get("userId") != user_id:
            raise Forbidden()

        offers = GetOperation(type_op = "get_offers", post_id = self.post_id, bearer = self.bearer).execute()

        route = GetOperation(type_op = "get_route", route_id = post.get("routeId"), bearer = self.bearer).execute()

        scores = GetOperation(type_op = "get_scores", offers = offers, bagCost = route.get("bagCost")).execute()

        for i in range(len(offers)):
            del offers[i]["postId"]
            offers[i]["score"] = scores[i]["score"]
        
        offers.sort(key = lambda offer: offer["score"], reverse = True)

        response = { 
            "data" : {
                "id": self.post_id,
                "expireAt": post.get("expireAt"),
                "route": {
                    "id": route.get("id"),
                    "flightId": route.get("flightId"),
                    "origin": {
                        "airportCode": route.get("sourceAirportCode"),
                        "country": route.get("sourceCountry")
                    },
                    "destiny": {
                        "airportCode": route.get("destinyAirportCode"),
                        "country": route.get("destinyCountry")
                    },
                    "bagCost": route.get("bagCost")
                },
                "plannedStartDate": route.get("plannedStartDate"),
                "plannedEndDate": route.get("plannedEndDate"),
                "createdAt": post.get("createdAt"),
                "offers": offers
            }
        }

        return response

        

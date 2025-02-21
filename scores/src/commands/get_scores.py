from .base_command import BaseCommand
from ..errors import BadRequest

class GetScores(BaseCommand):
    def __init__(self, offers):
        self.offers = offers

    def execute(self):
        if not isinstance(self.offers, list):
            raise BadRequest("Invalid request format, expected list of offers")
        
        results = []
        
        size_occupancy = {
            "LARGE": 1.0,
            "MEDIUM": 0.5,
            "SMALL": 0.25
        }
        
        for idx, offer in enumerate(self.offers):
            if not all(k in offer for k in ("offerId", "offer", "size", "bagCost")):
                raise BadRequest(f"Missing required fields at index {idx}")
            
            if offer["size"] not in size_occupancy:
                raise BadRequest(f"Invalid size value at index {idx}")
            
            try:
                offer_amount = float(offer["offer"])
            except ValueError:
                raise BadRequest(f"Invalid numerical value for offer amount at index {idx}")
            
            try:
                bag_cost = float(offer["bagCost"])
            except ValueError:
                raise BadRequest(f"Invalid numerical value for bag cost at index {idx}")
            
            utility = offer_amount - (size_occupancy[offer["size"]] * bag_cost)
            
            results.append({
                "offerId": offer["offerId"],
                "score": utility
            })
        
        return results

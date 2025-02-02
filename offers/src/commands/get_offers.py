from .base_command import BaseCommand
from ..session import Session
from ..models import Offer

class GetOffers(BaseCommand):
    def __init__(self, post=None, owner=None):
        self.post = post
        self.owner = owner
        
    def execute(self):
        session = Session()
        query = session.query(Offer)
        
        if self.post:
            query = query.filter(Offer.postId == self.post)

        if self.owner:
            query = query.filter(Offer.userId == self.owner)

        offers = query.all()
        session.close()
        
        return [
            {
                "id": str(offer.id),
                "postId": offer.postId,
                "description": offer.description,
                "size": offer.size.value,
                "fragile": offer.fragile,
                "offer": offer.offer,
                "createdAt": offer.createdAt.isoformat(),
                "userId": offer.userId
            }
            for offer in offers
        ]



        

        

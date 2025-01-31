from offers.src.errors.errors import BadRequest, NotFound
from .base_command import BaseCommand
from ..session import Session
from ..models import Offer
import uuid

class DeleteOffer(BaseCommand):

    def __init__(self, offer_id):
        self.offer_id = offer_id
        
    def execute(self):
        if not self.offer_id or not isinstance(self.offer_id, str):
            raise BadRequest()
        
        try:
            uuid.UUID(self.offer_id)
        except ValueError:
            raise BadRequest()
        
        session = Session()
        offer = session.query(Offer).filter_by(id=self.offer_id).first()

        if not offer:
            session.close()
            raise NotFound()
        
        session.delete(offer)
        session.commit()
        session.close()



        

        

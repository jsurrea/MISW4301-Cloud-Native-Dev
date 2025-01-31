from sqlalchemy.exc import IntegrityError
from offers.src.models.offer import SizeEnum
from users.src.models.user import User, UserJsonSchema
from .base_command import BaseCommand
from ..errors import BadRequest, PreconditionFailed
from ..session import Session
from ..models import Offer
import re

class CreateOffer(BaseCommand):
    def __init__(self, userId, postId, description, size, fragile, offer):
        self.userId = userId
        self.postId = postId
        self.description = description
        self.size = size
        self.fragile = fragile
        self.offer = offer

    def execute(self):
        if not self.userId or not self.postId or not self.description or not self.size or not self.fragile or not self.offer:
            raise BadRequest()
        
        if not isinstance(self.postId, str) or re.search(r'\s', self.postId) or re.search(r'\W', self.postId):
            raise BadRequest()
        
        if not isinstance(self.description, str):
            raise BadRequest()
        
        if not isinstance(self.size, str):
            raise BadRequest()
        
        if not isinstance(self.fragile, bool):
            raise BadRequest()
        
        if not isinstance(self.offer, int):
            raise BadRequest()
        
        if len(self.description) > 140 or self.size not in SizeEnum.__members__.values() or self.offer < 0:
            raise PreconditionFailed()

        session = Session()
        offer = Offer(
            postId = self.postId,
            userId = self.userId,
            description = self.description,
            size = self.size,
            fragile = self.fragile,
            offer = self.offer
        )

        try:
            session.add(offer)
            session.commit()
        except IntegrityError:
            session.rollback()
            session.close()
            raise PreconditionFailed()
        
        offer_data = {
            "id": offer.id,
            "userId": offer.userId,
            "createdAt": offer.createdAt.isoformat(),
        }
        
        session.close()

        return offer_data



        
    
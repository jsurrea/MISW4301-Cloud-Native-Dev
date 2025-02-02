from .model import Model, Base
from sqlalchemy import Column, String, Integer, Boolean, Enum
from marshmallow import Schema, fields
import enum
from marshmallow_enum import EnumField


class SizeEnum(enum.Enum):
    LARGE = 'LARGE'
    MEDIUM = 'MEDIUM'
    SMALL = 'SMALL'


class Offer(Model, Base):
    __tablename__ = 'offers'
    postId = Column(String)
    userId = Column(String)
    description = Column(String(140))
    size = Column(Enum(SizeEnum), default = SizeEnum.LARGE)
    fragile = Column(Boolean)
    offer = Column(Integer)
    

    def __init__(self, postId, userId, description, size, fragile, offer):
        Model.__init__(self)
        self.postId = postId
        self.userId = userId
        self.description = description
        self.size = size
        self.fragile = fragile
        self.offer = offer


class OfferJsonSchema(Schema):
    id = fields.Str()
    postId = fields.Str()
    userId = fields.Str()
    description = fields.Str()
    size = EnumField(SizeEnum, by_value=True)
    fragile = fields.Bool()
    offer = fields.Int()
    createdAt = fields.DateTime()
 
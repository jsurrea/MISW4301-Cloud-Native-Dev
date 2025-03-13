from .model import Model, Base
from sqlalchemy import Column, String
from marshmallow import Schema, fields


class CreditCard(Model, Base):
    __tablename__ = "credit_cards"
    token = Column(String(256), nullable=False, unique=True)
    userId = Column(String, nullable=False)
    userEmail = Column(String, nullable=False)
    lastFourDigits = Column(String(4), nullable=False)
    ruv = Column(String, nullable=False, unique=True)
    issuer = Column(String, nullable=False)
    status = Column(String, nullable=False, default="POR_VERIFICAR")

    def __init__(self, token, userId, userEmail, lastFourDigits, ruv, issuer, status):
        Model.__init__(self)
        self.token = token
        self.userId = userId
        self.userEmail = userEmail
        self.lastFourDigits = lastFourDigits
        self.ruv = ruv
        self.issuer = issuer
        self.status = status


class CreditCardJsonSchema(Schema):
    id = fields.Str()
    token = fields.Str()
    userId = fields.Str()
    lastFourDigits = fields.Str()
    ruv = fields.Str()
    issuer = fields.Str()
    status = fields.Str()
    createdAt = fields.DateTime()
    updatedAt = fields.DateTime()

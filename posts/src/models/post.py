from .model import Model, Base
from sqlalchemy import Column, DateTime, String
from marshmallow import Schema, fields


class Post(Model, Base):
    __tablename__ = "posts"
    routeId = Column(String, nullable=False)
    userId = Column(String, nullable=False)
    expireAt = Column(DateTime, nullable=False)

    def __init__(self, routeId, userId, expireAt):
        Model.__init__(self)
        self.routeId = routeId
        self.userId = userId
        self.expireAt = expireAt


class PostJsonSchema(Schema):
    id = fields.Str()
    routeId = fields.Str()
    userId = fields.Str()
    expireAt = fields.DateTime()
    createdAt = fields.DateTime()
    updatedAt = fields.DateTime()

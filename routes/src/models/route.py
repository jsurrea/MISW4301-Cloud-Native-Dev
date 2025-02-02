from .model import Model, Base
from sqlalchemy import Column, String, Integer, DateTime
from marshmallow import Schema, fields
from marshmallow_enum import EnumField
import enum

class Route(Model, Base):
    __tablename__ = 'routes'
    flightId = Column(String, unique=True)
    sourceAirportCode = Column(String)
    sourceCountry = Column(String)
    destinyAirportCode = Column(String)
    destinyCountry = Column(String)
    bagCost = Column(Integer)
    plannedStartDate = Column(DateTime)
    plannedEndDate = Column(DateTime)

    def __init__(self, flightId, sourceAirportCode, sourceCountry, destinyAirportCode, destinyCountry, 
                bagCost, plannedStartDate, plannedEndDate):
        Model.__init__(self)
        self.flightId = flightId
        self.sourceAirportCode = sourceAirportCode
        self.sourceCountry = sourceCountry
        self.destinyAirportCode = destinyAirportCode
        self.destinyCountry = destinyCountry
        self.bagCost = bagCost
        self.plannedStartDate = plannedStartDate
        self.plannedEndDate = plannedEndDate


class RouteJsonSchema(Schema):
    id = fields.Str()
    flightId = fields.Str()
    sourceAirportCode = fields.Str()
    sourceCountry = fields.Str()
    destinyAirportCode = fields.Str()
    destinyCountry = fields.Str()
    bagCost = fields.Int()
    plannedStartDate = fields.DateTime()
    plannedEndDate = fields.DateTime()
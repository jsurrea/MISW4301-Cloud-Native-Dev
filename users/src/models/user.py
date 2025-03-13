from .model import Model, Base
from sqlalchemy import Column, DateTime, String, Enum
import enum
from marshmallow import Schema, fields
from marshmallow_enum import EnumField

class StatusEnum(enum.Enum):
    POR_VERIFICAR = 'POR_VERIFICAR'
    NO_VERIFICADO = 'NO_VERIFICADO'
    VERIFICADO = 'VERIFICADO'


class User(Model, Base):
    __tablename__ = 'users'
    username = Column(String, unique=True)
    email = Column(String, unique=True)
    phoneNumber = Column(String, nullable = True)
    dni = Column(String, nullable = True)
    fullName = Column(String, nullable = True)
    password = Column(String)
    salt = Column(String)
    token = Column(String, nullable = True, default = None)
    status = Column(Enum(StatusEnum), default = StatusEnum.POR_VERIFICAR)
    expireAt = Column(DateTime, nullable = True, default = None)

    def __init__(self, username, email, password, salt, phoneNumber = None, dni = None, fullName = None):
        Model.__init__(self)
        self.username = username
        self.email = email
        self.password = password
        self.salt = salt
        self.phoneNumber = phoneNumber
        self.dni = dni
        self.fullName = fullName

class UserJsonSchema(Schema):
    id = fields.Str()
    username = fields.Str()
    email = fields.Str()
    fullName = fields.Str()
    dni = fields.Str()
    phoneNumber = fields.Str()
    status = EnumField(StatusEnum, by_value=True)

    



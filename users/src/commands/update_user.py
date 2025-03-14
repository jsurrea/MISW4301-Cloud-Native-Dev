from .base_command import BaseCommand
from ..session import Session
from ..models import User, StatusEnum
from ..errors import NotFound, BadRequest, Unauthorized

class UpdateUser(BaseCommand):
    def __init__(self, id, data):
        self.id = id
        self.data = data

    def execute(self):

        keys = ['status', 'dni', 'fullName', 'phoneNumber']
        at_least_one = False
        for i in keys:
            if i in self.data:
                at_least_one = True

        if not at_least_one:
            raise BadRequest()
        
        for i in self.data.keys():
            if i not in keys:
                raise BadRequest()

        
        session = Session()

        user = session.query(User).get(self.id)

        if not user:
            session.close()
            raise NotFound()

        status = self.data.get('status', user.status)
        dni = self.data.get('dni', user.dni)
        fullName = self.data.get('fullName', user.fullName)
        phoneNumber = self.data.get('phoneNumber', user.phoneNumber)

        if status not in StatusEnum.__members__:
            session.close()
            raise BadRequest()
        
        if status != StatusEnum.VERIFICADO:
            session.close()
            raise Unauthorized()
        
        if not isinstance(dni, str) and dni != None:
            session.close()
            raise BadRequest()
        
        if not isinstance(fullName, str) and fullName != None:
            session.close()
            raise BadRequest()
        
        if not isinstance(phoneNumber, str) and phoneNumber != None:
            session.close()
            raise BadRequest()
        
        user.status = StatusEnum[status]
        user.dni = dni
        user.fullName = fullName
        user.phoneNumber = phoneNumber

        session.commit()
        session.close()

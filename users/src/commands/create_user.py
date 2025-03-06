from .send_verification_request import SendVerificationRequest
from .base_command import BaseCommand
from ..errors import BadRequest, PreconditionFailed
from ..session import Session
from ..models import User
import bcrypt
from sqlalchemy.exc import IntegrityError
import re

class CreateUser(BaseCommand):
    def __init__(self, username, password, email, dni, fullName, phoneNumber):
        self.username = username
        self.password = password
        self.email = email
        self.dni = dni
        self.fullName = fullName
        self.phoneNumber = phoneNumber

    def execute(self):
        if not self.username or not self.password or not self.email:
            raise BadRequest()
        
        if not isinstance(self.username, str) or re.search(r'\s', self.username) or re.search(r'\W', self.username):
            raise BadRequest()
        
        email_pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not isinstance(self.email, str) or not re.match(email_pattern, self.email):
            raise BadRequest()
        
        if not isinstance(self.phoneNumber, str) and self.phoneNumber != None:
            raise BadRequest()
        
        if not isinstance(self.dni, str) and self.dni != None:
            raise BadRequest()
        
        if not isinstance(self.fullName, str) and self.fullName != None:
            raise BadRequest()
        
        if not isinstance(self.password, str):
            raise BadRequest()
        
        salt = bcrypt.gensalt()

        password_salt = self.password.encode('utf-8') + salt

        hashed_password = bcrypt.hashpw(password_salt, bcrypt.gensalt())

        session = Session()
        user = User(self.username, self.email, hashed_password.decode('utf-8'), salt.decode('utf-8'), self.phoneNumber, self.dni, self.fullName)

        try:
            session.add(user)
            session.commit()
        except(IntegrityError) as e:
            session.rollback()
            session.close()
            raise PreconditionFailed()

        id = str(user.id)
        createdAt = str(user.createdAt.isoformat(timespec='seconds'))

        verification_response = SendVerificationRequest(user).execute()

        session.close()


        return id, createdAt, verification_response



        
    
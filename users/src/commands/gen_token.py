from .base_command import BaseCommand
from ..errors import BadRequest, NotFound, Unauthorized
from ..session import Session
from ..models import User, StatusEnum
import bcrypt
import uuid
from datetime import datetime, timedelta
from pytz import timezone

class GenToken(BaseCommand):
    def __init__(self, username, password):
        self.username = username
        self.password = password

    def execute(self):
        
        if not self.username or not self.password:
            raise BadRequest()
        
        session = Session()
        user = session.query(User).filter_by(username = self.username).first()

        if not user:
            session.close()
            raise NotFound()
        
        entered_pass_salt = self.password.encode('utf-8') + user.salt.encode('utf-8')

        is_correct = bcrypt.checkpw(entered_pass_salt, user.password.encode('utf-8'))

        if not is_correct:
            session.close()
            raise NotFound()
        
        if user.status != StatusEnum.VERIFICADO:
            session.close()
            raise Unauthorized()
        
        utc = timezone('UTC')

        id = str(user.id)
        token = str(uuid.uuid4())
        expireAt = datetime.now(utc) + timedelta(hours = 2)

        user.token = token
        user.expireAt = expireAt

        session.commit()
        session.close()

        return id, token, str(expireAt.strftime('%Y-%m-%dT%H:%M:%S'))


from .base_command import BaseCommand
from ..errors import Forbidden, Unauthorized
from ..session import Session
from ..models import User, UserJsonSchema, StatusEnum
from pytz import timezone
from datetime import datetime
from datetime import timezone as tz

class UserInfo(BaseCommand):

    def __init__(self, bearer):
        self.bearer = bearer
        
    def execute(self):
        if not self.bearer or not self.bearer.startswith('Bearer '):
            raise Forbidden()
        
        entered_token = self.bearer.split(' ')[1]
        
        session = Session()

        user = session.query(User).filter_by(token = entered_token).first()

        if not user:
            session.close()
            raise Unauthorized()
        
        if user.status != StatusEnum.VERIFICADO:
            session.close()
            raise Unauthorized()
        

        expiresAt = user.expireAt.replace(tzinfo=tz.utc)
        schema = UserJsonSchema()
        json = schema.dump(user)

        session.close()
        
        utc = timezone('UTC')
        now = datetime.now(utc)

        if expiresAt < now:
            raise Unauthorized()
        
        return json



        

        

from .base_command import BaseCommand
from ..session import Session
from ..models import User

class ResetDatabase(BaseCommand):
    def __init__(self):
        pass

    def execute(self):
        session = Session()
        session.query(User).delete()
        session.commit()
        session.close()
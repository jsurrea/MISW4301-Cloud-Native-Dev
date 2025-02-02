from .base_command import BaseCommand
from ..session import Session
from ..models import Offer

class ResetDatabase(BaseCommand):
    def __init__(self):
        pass

    def execute(self):
        session = Session()
        session.query(Offer).delete()
        session.commit()
        session.close()
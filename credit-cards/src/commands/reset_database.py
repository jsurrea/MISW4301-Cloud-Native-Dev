from .base_command import BaseCommand
from ..session import get_session
from ..models import CreditCard


class ResetDatabase(BaseCommand):
    def __init__(self):
        pass

    def execute(self):
        session = get_session()
        session.query(CreditCard).delete()
        session.commit()
        session.close()

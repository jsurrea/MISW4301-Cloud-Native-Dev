from .base_command import BaseCommand
from ..session import Session
from ..models import Post


class ResetDatabase(BaseCommand):
    def __init__(self):
        pass

    def execute(self):
        session = Session()
        session.query(Post).delete()
        session.commit()
        session.close()

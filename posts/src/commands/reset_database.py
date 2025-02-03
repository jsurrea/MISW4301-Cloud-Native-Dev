from .base_command import BaseCommand
from ..session import get_session
from ..models import Post


class ResetDatabase(BaseCommand):
    def __init__(self):
        pass

    def execute(self):
        session = get_session()
        session.query(Post).delete()
        session.commit()
        session.close()

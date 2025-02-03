from .base_command import BaseCommand
from ..session import get_session
from ..models import Post
from ..errors import NotFound, BadRequest
import uuid


class DeletePost(BaseCommand):
    def __init__(self, post_id):
        self.post_id = post_id

    def execute(self):
        if not self.post_id or not isinstance(self.post_id, str):
            raise BadRequest()

        try:
            uuid.UUID(self.post_id)
        except ValueError:
            raise BadRequest()

        session = get_session()
        post = session.query(Post).filter_by(id=self.post_id).first()

        if not post:
            session.close()
            raise NotFound()

        session.delete(post)
        session.commit()
        session.close()

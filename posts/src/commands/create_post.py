from .base_command import BaseCommand
from ..errors import BadRequest, PreconditionFailed
from ..session import get_session
from ..models import Post
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone


class CreatePost(BaseCommand):
    def __init__(self, userId: str, routeId: str, expireAt: str):
        self.userId = userId
        self.routeId = routeId
        self.expireAt = expireAt

    def execute(self):
        if not self.userId or not self.routeId or not self.expireAt:
            raise BadRequest()

        try:
            expire_at_datetime = datetime.fromisoformat(self.expireAt)
            if expire_at_datetime.tzinfo is None:
                expire_at_datetime = expire_at_datetime.replace(
                    tzinfo=timezone.utc,
                )
        except ValueError:
            raise BadRequest()

        if expire_at_datetime <= datetime.now(timezone.utc):
            raise PreconditionFailed("La fecha expiración no es válida")

        session = get_session()
        post = Post(
            routeId=self.routeId,
            userId=self.userId,
            expireAt=expire_at_datetime,
        )

        try:
            session.add(post)
            session.commit()
        except IntegrityError:
            session.rollback()
            session.close()
            raise PreconditionFailed()

        post_data = {
            "id": post.id,
            "userId": post.userId,
            "createdAt": post.createdAt.isoformat(),
        }

        session.close()

        return post_data

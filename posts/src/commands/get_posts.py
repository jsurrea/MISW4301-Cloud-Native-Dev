from .base_command import BaseCommand
from ..session import get_session
from ..models import Post
from ..errors import BadRequest
from datetime import datetime, timezone


class GetPosts(BaseCommand):
    def __init__(self, expire=None, route=None, owner=None):
        self.expire = expire
        self.route = route
        self.owner = owner

    def execute(self):
        session = get_session()
        query = session.query(Post)

        if self.expire is not None:
            if self.expire not in ["true", "false"]:
                session.close()
                raise BadRequest()
            expire_filter = (
                datetime.now(timezone.utc) >= Post.expireAt
                if self.expire == "true"
                else datetime.now(timezone.utc) < Post.expireAt
            )
            query = query.filter(expire_filter)

        if self.route:
            query = query.filter(Post.routeId == self.route)

        if self.owner:
            query = query.filter(Post.userId == self.owner)

        posts = query.all()
        session.close()

        return [
            {
                "id": post.id,
                "routeId": post.routeId,
                "userId": post.userId,
                "expireAt": post.expireAt.isoformat(),
                "createdAt": post.createdAt.isoformat(),
            }
            for post in posts
        ]

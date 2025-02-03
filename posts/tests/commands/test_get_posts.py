import unittest
from unittest.mock import MagicMock, patch
from src.commands.get_posts import GetPosts
from src.errors import BadRequest
from datetime import datetime, timezone
import uuid


class TestGetPosts(unittest.TestCase):
    def setUp(self):
        self.mock_session = patch(
            "src.commands.get_posts.get_session",
        ).start()

        self.mock_post = patch(
            "src.models.Post",
        ).start()

    def tearDown(self):
        patch.stopall()

    def test_get_posts_invalid_expire(self):
        with self.assertRaises(BadRequest):
            GetPosts(expire="invalid").execute()

    def test_get_posts_filtering(self):
        query = self.mock_session.return_value.query.return_value
        query.filter.return_value.all.return_value = []
        result = GetPosts(
            expire="true",
            route="route123",
            owner="user123",
        ).execute()
        self.assertEqual(result, [])

    def test_get_posts_success(self):
        mock_post_instance = MagicMock()
        mock_post_instance.id = str(uuid.uuid4())
        mock_post_instance.routeId = "route123"
        mock_post_instance.userId = "user123"
        mock_post_instance.expireAt = datetime.now(timezone.utc)
        mock_post_instance.createdAt = datetime.now(timezone.utc)

        query = self.mock_session.return_value.query.return_value
        query.all.return_value = [mock_post_instance]

        result = GetPosts().execute()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], str(mock_post_instance.id))
        self.assertEqual(result[0]["routeId"], "route123")
        self.assertEqual(result[0]["userId"], "user123")
        self.assertEqual(
            result[0]["expireAt"],
            mock_post_instance.expireAt.isoformat(),
        )
        self.assertEqual(
            result[0]["createdAt"],
            mock_post_instance.createdAt.isoformat(),
        )

        self.mock_session.return_value.close.assert_called_once()

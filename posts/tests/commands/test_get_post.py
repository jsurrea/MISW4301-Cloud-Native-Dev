import unittest
from unittest.mock import MagicMock, patch
from src.commands.get_post import GetPost
from src.errors import BadRequest, NotFound
from datetime import datetime, timezone
import uuid


class TestGetPost(unittest.TestCase):
    def setUp(self):
        self.mock_session = patch(
            "src.commands.get_post.get_session",
        ).start()

        self.mock_post = patch(
            "src.models.Post",
        ).start()

    def tearDown(self):
        patch.stopall()

    def test_get_post_missing_id(self):
        with self.assertRaises(BadRequest):
            GetPost(None).execute()

    def test_get_post_invalid_id(self):
        with self.assertRaises(BadRequest):
            GetPost("invalid-uuid").execute()

    def test_get_post_not_found(self):
        query = self.mock_session.return_value.query.return_value
        query.filter_by.return_value.first.return_value = None
        with self.assertRaises(NotFound):
            GetPost(str(uuid.uuid4())).execute()

    def test_get_post_success(self):
        mock_post_instance = MagicMock()
        mock_post_instance.id = str(uuid.uuid4())
        mock_post_instance.routeId = "route123"
        mock_post_instance.userId = "user123"
        mock_post_instance.expireAt = datetime.now(timezone.utc)
        mock_post_instance.createdAt = datetime.now(timezone.utc)

        query = self.mock_session.return_value.query.return_value
        query.filter_by.return_value.first.return_value = mock_post_instance

        post_id = str(uuid.uuid4())
        result = GetPost(post_id).execute()

        self.assertEqual(result["id"], str(mock_post_instance.id))
        self.assertEqual(result["routeId"], "route123")
        self.assertEqual(result["userId"], "user123")
        self.assertEqual(
            result["expireAt"],
            mock_post_instance.expireAt.isoformat(),
        )
        self.assertEqual(
            result["createdAt"],
            mock_post_instance.createdAt.isoformat(),
        )

        self.mock_session.return_value.close.assert_called_once()

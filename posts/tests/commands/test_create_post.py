import unittest
from unittest.mock import MagicMock, patch
from src.commands.create_post import CreatePost
from src.errors import BadRequest, PreconditionFailed
from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError


class TestCreatePost(unittest.TestCase):
    def setUp(self):
        self.mock_session = patch(
            "src.commands.create_post.get_session",
        ).start()
        self.mock_post = patch(
            "src.models.Post",
        ).start()

        self.mock_post.return_value.id = "mocked_id"
        self.mock_post.return_value.userId = "user123"
        self.mock_post.return_value.createdAt = datetime.now(timezone.utc)

    def tearDown(self):
        patch.stopall()

    def test_create_post_missing_parameters(self):
        with self.assertRaises(BadRequest):
            CreatePost(
                None,
                "route123",
                "2025-12-31T12:00:00+00:00",
            ).execute()

    def test_create_post_invalid_date_format(self):
        with self.assertRaises(BadRequest):
            CreatePost(
                "user123",
                "route123",
                "invalid-date",
            ).execute()

    def test_create_post_expired_date(self):
        past_date = (
            datetime.now(timezone.utc)
            - timezone.utc.utcoffset(None)
            - timedelta(days=1)
        ).isoformat()
        with self.assertRaises(PreconditionFailed):
            CreatePost(
                "user123",
                "route123",
                past_date,
            ).execute()

    def test_create_post_success(self):
        self.mock_session.return_value.add = MagicMock()
        self.mock_session.return_value.commit = MagicMock()
        self.mock_session.return_value.close = MagicMock()

        future_date = (
            datetime.now(timezone.utc)
            + timezone.utc.utcoffset(None)
            + timedelta(days=1)
        ).isoformat()
        future_date = future_date.replace("+00:00", "")

        command = CreatePost(
            "user123",
            "route123",
            future_date,
        )
        result = command.execute()

        self.assertIn("id", result)
        self.assertIn("createdAt", result)
        self.assertEqual(result["userId"], "user123")
        self.mock_session.return_value.add.assert_called_once()
        self.mock_session.return_value.commit.assert_called_once()
        self.mock_session.return_value.close.assert_called_once()

    def test_create_post_integrity_error(self):
        self.mock_session.return_value.add = MagicMock()
        self.mock_session.return_value.rollback = MagicMock()
        self.mock_session.return_value.close = MagicMock()
        self.mock_session.return_value.commit.side_effect = IntegrityError(
            statement="INSERT INTO posts ...",
            params={},
            orig=Exception("Integrity constraint violated"),
        )

        future_date = (
            datetime.now(timezone.utc)
            + timezone.utc.utcoffset(None)
            + timedelta(days=1)
        ).isoformat()

        with self.assertRaises(PreconditionFailed):
            CreatePost(
                "user123",
                "route123",
                future_date,
            ).execute()

        self.mock_session.return_value.rollback.assert_called_once()
        self.mock_session.return_value.close.assert_called_once()

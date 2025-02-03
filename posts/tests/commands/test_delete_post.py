import unittest
from unittest.mock import MagicMock, patch
from src.commands.delete_post import DeletePost
from src.errors import BadRequest, NotFound
import uuid


class TestDeletePost(unittest.TestCase):
    def setUp(self):
        self.mock_session = patch(
            "src.commands.delete_post.get_session",
        ).start()
        self.mock_post = patch("src.models.Post").start()

    def tearDown(self):
        patch.stopall()

    def test_delete_post_missing_id(self):
        with self.assertRaises(BadRequest):
            DeletePost(None).execute()

    def test_delete_post_invalid_id(self):
        with self.assertRaises(BadRequest):
            DeletePost("invalid-uuid").execute()

    def test_delete_post_not_found(self):
        query = self.mock_session.return_value.query.return_value
        query.filter_by.return_value.first.return_value = None
        with self.assertRaises(NotFound):
            DeletePost(str(uuid.uuid4())).execute()

    def test_delete_post_success(self):
        mock_post_instance = MagicMock()
        query = self.mock_session.return_value.query.return_value
        query.filter_by.return_value.first.return_value = mock_post_instance
        self.mock_session.return_value.delete = MagicMock()
        self.mock_session.return_value.commit = MagicMock()
        self.mock_session.return_value.close = MagicMock()

        post_id = str(uuid.uuid4())
        DeletePost(post_id).execute()

        self.mock_session.return_value.delete.assert_called_once_with(
            mock_post_instance
        )
        self.mock_session.return_value.commit.assert_called_once()
        self.mock_session.return_value.close.assert_called_once()

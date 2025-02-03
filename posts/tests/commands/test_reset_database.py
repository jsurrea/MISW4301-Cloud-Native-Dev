import unittest
from unittest.mock import MagicMock, patch
from src.commands.reset_database import ResetDatabase


class TestResetDatabase(unittest.TestCase):
    def setUp(self):
        self.mock_session = patch(
            "src.commands.reset_database.get_session",
        ).start()

    def tearDown(self):
        patch.stopall()

    def test_reset_database_execute(self):
        mock_session_instance = self.mock_session.return_value
        mock_session_instance.query.return_value.delete = MagicMock()
        mock_session_instance.commit = MagicMock()
        mock_session_instance.close = MagicMock()

        ResetDatabase().execute()

        mock_session_instance.query.return_value.delete.assert_called_once()
        mock_session_instance.commit.assert_called_once()
        mock_session_instance.close.assert_called_once()

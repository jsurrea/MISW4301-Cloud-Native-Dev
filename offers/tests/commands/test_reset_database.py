from unittest.mock import MagicMock
from src.commands.reset_database import ResetDatabase


class TestResetDatabase():
    

    def test_reset_database(self, mocker):
        mock_session = mocker.patch("src.commands.reset_database.Session", autospec=True)

        mock_query = MagicMock()
        mock_session.return_value.query.return_value = mock_query

        ResetDatabase().execute()

        mock_query.delete.assert_called()
        mock_session.return_value.commit.assert_called()
        mock_session.return_value.close.assert_called()
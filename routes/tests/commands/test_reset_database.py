import pytest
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



    def test_reset_database_rollback_on_exception(self, mocker):
        """Prueba que se ejecuta rollback cuando ocurre una excepción."""
        mock_session = mocker.patch("src.commands.reset_database.Session", autospec=True)

        mock_query = MagicMock()
        mock_session.return_value.query.return_value = mock_query

        # Simular que delete lanza una excepción
        mock_query.delete.side_effect = Exception("Error en la base de datos")

        with pytest.raises(Exception, match="Error en la base de datos"):
            ResetDatabase().execute()

        mock_session.return_value.rollback.assert_called()
        mock_session.return_value.commit.assert_not_called()  # No debe llamar commit
        mock_session.return_value.close.assert_called()
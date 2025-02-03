import unittest
from unittest.mock import patch, MagicMock
import src.session as session_module


class TestDatabaseSession(unittest.TestCase):
    def setUp(self):
        self.mock_env = patch.dict(
            "os.environ",
            {
                "DB_USER": "test_user",
                "DB_PASSWORD": "test_pass",
                "DB_HOST": "test_host",
                "DB_PORT": "5432",
                "DB_NAME": "test_db",
            },
        ).start()

        self.mock_create_engine = patch(
            "src.session.create_engine",
            return_value=MagicMock(),
        ).start()

        self.mock_sessionmaker = patch(
            "src.session.sessionmaker",
        ).start()

        session_module._engine = None
        session_module._Session = None

    def tearDown(self):
        patch.stopall()

    def test_get_engine_creates_new_instance(self):
        engine = session_module.get_engine()
        self.mock_create_engine.assert_called_once_with(
            "postgresql://test_user:test_pass@test_host:5432/test_db",
        )
        self.assertIsNotNone(engine)

    def test_get_engine_returns_existing_instance(self):
        first_engine = session_module.get_engine()
        second_engine = session_module.get_engine()
        self.mock_create_engine.assert_called_once()
        self.assertEqual(first_engine, second_engine)

    def test_get_session_creates_new_session(self):
        mock_session_instance = MagicMock()
        self.mock_sessionmaker.return_value = MagicMock(
            return_value=mock_session_instance
        )
        session = session_module.get_session()
        self.mock_sessionmaker.assert_called_once()
        self.assertIsNotNone(session)

    def test_get_session_returns_existing_session(self):
        first_session = session_module.get_session()
        second_session = session_module.get_session()
        self.mock_sessionmaker.assert_called_once()
        self.assertEqual(first_session, second_session)

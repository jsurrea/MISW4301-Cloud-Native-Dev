import unittest
from unittest.mock import patch, MagicMock
from src.auth import get_user_id_from_token
from src.errors import Forbidden, Unauthorized


class TestGetUserIdFromToken(unittest.TestCase):
    def setUp(self):
        self.mock_users_path = patch.dict(
            "os.environ",
            {
                "USERS_PATH": "http://mocked-api",
            },
        ).start()
        self.mock_requests_get = patch("requests.get").start()

    def tearDown(self):
        patch.stopall()

    def test_get_user_id_success(self):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "user123"}

        self.mock_requests_get.return_value = mock_response

        user_id = get_user_id_from_token("Bearer valid-token")
        self.assertEqual(user_id, "user123")
        self.mock_requests_get.assert_called_once_with(
            "http://mocked-api/users/me",
            headers={"Authorization": "Bearer valid-token"},
        )

    def test_get_user_id_no_auth_header(self):
        with self.assertRaises(Forbidden):
            get_user_id_from_token(None)

    def test_get_user_id_unauthorized(self):
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.json.return_value = {}

        self.mock_requests_get.return_value = mock_response

        with self.assertRaises(Unauthorized):
            get_user_id_from_token("Bearer invalid-token")

    def test_get_user_id_with_403_response(self):
        mock_response = MagicMock()
        mock_response.status_code = 403
        mock_response.json.return_value = {}

        self.mock_requests_get.return_value = mock_response

        with self.assertRaises(Unauthorized):
            get_user_id_from_token("Bearer no-permission-token")

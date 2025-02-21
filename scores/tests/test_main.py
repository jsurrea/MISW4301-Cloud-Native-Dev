import unittest
from unittest.mock import patch
from flask import Blueprint, Flask
from src.errors import ApiError


class TestMainApp(unittest.TestCase):
    def setUp(self):
        with (
            patch(
                "src.blueprints.get_scores_blueprint",
                return_value=Blueprint("scores", __name__),
            ),
        ):
            import src.main as main_module

            self.app = main_module.app

    def test_flask_app_initialization(self):
        self.assertIsInstance(self.app, Flask)

    def test_api_error_handler(self):
        mock_api_error = ApiError("Error de prueba")

        @self.app.route("/test-error")
        def raise_error():
            raise mock_api_error

        with self.app.test_client() as client:
            response = client.get("/test-error")

            self.assertEqual(response.status_code, 422)
            self.assertEqual(response.get_json(), {"msg": "Error de prueba"})

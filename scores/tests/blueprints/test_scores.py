import unittest
from flask import Flask
from src.blueprints.scores import get_scores_blueprint


class TestScoresBlueprint(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.register_blueprint(get_scores_blueprint())
        self.client = app.test_client()

    def test_list_scores(self):
        response = self.client.post(
            "/scores",
            json=[
                {
                    "offerId": "id1",
                    "offer": 100,
                    "size": "MEDIUM",
                    "bagCost": 50,
                }
            ],
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            [
                {
                    "offerId": "id1",
                    "score": 75.0,
                }
            ],
        )

    def test_reset_db(self):
        response = self.client.post("/scores/reset")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "msg": "Todos los datos fueron eliminados",
            },
        )

    def test_health_check(self):
        response = self.client.get("/scores/ping")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.decode("utf-8"),
            "pong",
        )

import unittest
from flask import Flask
from unittest.mock import patch
from scores.src.blueprints.scores import get_scores_blueprint


class TestScoresBlueprint(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.register_blueprint(get_scores_blueprint())
        self.client = app.test_client()

    def tearDown(self):
        patch.stopall()

    @patch(
        "src.commands.GetScores.execute",
        return_value=[
            {
                "offerId": "id1",
                "score": 10.2,
            }
        ],
    )
    def test_list_scores(self, mock_get_scores):
        response = self.client.post(
            "/scores",
        )
        mock_get_scores.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            [
                {
                    "offerId": "id1",
                    "score": 10.2,
                }
            ],
        )

    @patch("src.commands.ResetDatabase.execute")
    def test_reset_db(self, mock_reset_db):
        response = self.client.score("/scores/reset")
        mock_reset_db.assert_called_once()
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

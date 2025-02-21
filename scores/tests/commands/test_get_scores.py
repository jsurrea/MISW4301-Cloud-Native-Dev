import unittest
from src.commands.get_scores import GetScores
from src.errors import BadRequest


class TestGetScores(unittest.TestCase):
    def test_get_scores_invalid_format(self):
        with self.assertRaises(BadRequest) as context:
            GetScores("invalid").execute()
        self.assertEqual(
            str(context.exception), "Invalid request format, expected list of offers"
        )

    def test_get_scores_missing_fields(self):
        offers = [{"offerId": "123", "offer": 100}]
        with self.assertRaises(BadRequest) as context:
            GetScores(offers).execute()
        self.assertIn("Missing required fields", str(context.exception))

    def test_get_scores_invalid_size(self):
        offers = [{"offerId": "123", "offer": 100, "size": "INVALID", "bagCost": 50}]
        with self.assertRaises(BadRequest) as context:
            GetScores(offers).execute()
        self.assertIn("Invalid size value", str(context.exception))

    def test_get_scores_invalid_numerical_values_offer_amount(self):
        offers = [{"offerId": "123", "offer": "abc", "size": "LARGE", "bagCost": 50}]
        with self.assertRaises(BadRequest) as context:
            GetScores(offers).execute()
        self.assertIn(
            "Invalid numerical value for offer amount at index 0",
            str(context.exception),
        )

    def test_get_scores_invalid_numerical_values_bag_cost(self):
        offers = [{"offerId": "123", "offer": 50, "size": "LARGE", "bagCost": "abc"}]
        with self.assertRaises(BadRequest) as context:
            GetScores(offers).execute()
        self.assertIn(
            "Invalid numerical value for bag cost at index 0",
            str(context.exception),
        )

    def test_get_scores_success(self):
        offers = [
            {"offerId": "123", "offer": 200, "size": "MEDIUM", "bagCost": 50},
            {"offerId": "456", "offer": 150, "size": "SMALL", "bagCost": 40},
        ]

        expected_result = [
            {"offerId": "123", "score": 175.0},
            {"offerId": "456", "score": 140.0},
        ]

        result = GetScores(offers).execute()
        self.assertEqual(result, expected_result)

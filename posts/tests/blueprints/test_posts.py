import unittest
from flask import Flask
from unittest.mock import patch
from src.blueprints.posts import get_posts_blueprint


class TestPostsBlueprint(unittest.TestCase):
    def setUp(self):
        self.mock_get_user = patch(
            "src.blueprints.posts.get_user_id_from_token",
            return_value="user123",
        ).start()

        app = Flask(__name__)
        app.register_blueprint(get_posts_blueprint())
        self.client = app.test_client()

    def tearDown(self):
        patch.stopall()

    @patch(
        "src.commands.CreatePost.execute",
        return_value={
            "id": "post1",
            "routeId": "route123",
            "expireAt": "2025-12-31",
        },
    )
    def test_create_post(self, mock_create_post):
        response = self.client.post(
            "/posts",
            json={
                "routeId": "route123",
                "expireAt": "2025-12-31",
            },
            headers={
                "Authorization": "Bearer token",
            },
        )
        mock_create_post.assert_called_once()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json(),
            {
                "id": "post1",
                "routeId": "route123",
                "expireAt": "2025-12-31",
            },
        )

    @patch(
        "src.commands.GetPosts.execute",
        return_value=[
            {
                "id": "post1",
                "routeId": "route123",
            }
        ],
    )
    def test_list_posts(self, mock_get_posts):
        response = self.client.get(
            "/posts?owner=me",
            headers={
                "Authorization": "Bearer token",
            },
        )
        mock_get_posts.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            [
                {
                    "id": "post1",
                    "routeId": "route123",
                }
            ],
        )

    @patch(
        "src.commands.GetPost.execute",
        return_value={
            "id": "post1",
            "routeId": "route123",
        },
    )
    def test_get_post(self, mock_get_post):
        response = self.client.get(
            "/posts/post1",
            headers={
                "Authorization": "Bearer token",
            },
        )
        mock_get_post.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "id": "post1",
                "routeId": "route123",
            },
        )

    @patch("src.commands.DeletePost.execute")
    def test_delete_post(self, mock_delete_post):
        response = self.client.delete(
            "/posts/post1",
            headers={
                "Authorization": "Bearer token",
            },
        )
        mock_delete_post.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "msg": "la publicación fue eliminada",
            },
        )

    @patch("src.commands.ResetDatabase.execute")
    def test_reset_db(self, mock_reset_db):
        response = self.client.post("/posts/reset")
        mock_reset_db.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "msg": "Todos los datos fueron eliminados",
            },
        )

    def test_health_check(self):
        response = self.client.get("/posts/ping")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.decode("utf-8"),
            "pong",
        )

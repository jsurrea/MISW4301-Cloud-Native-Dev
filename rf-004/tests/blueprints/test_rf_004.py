import pytest
from unittest.mock import patch, MagicMock
from flask import Flask
from src.blueprints.rf_004 import rf_004_blueprint
from src.errors import ApiError

@pytest.fixture
def client():
    app = Flask(__name__)
    app.register_blueprint(rf_004_blueprint)
    return app.test_client()

@pytest.fixture
def mock_request_headers():
    return {"Authorization": "Bearer test_token"}

@pytest.fixture
def mock_request_body():
    return {
        "description": "Test offer",
        "size": "medium",
        "fragile": True,
        "offer": 100
    }

# Caso exitoso: Se crea la oferta correctamente
@patch("src.blueprints.rf_004.CheckPostForOffer")
@patch("src.blueprints.rf_004.OfferOperations")
@patch("src.blueprints.rf_004.ScoreOperations")
@patch("src.blueprints.rf_004.SagaLogger")
def test_create_offer_success(mock_saga_logger, mock_score_operations, mock_offer_operations, mock_check_post, client, mock_request_headers, mock_request_body):
    mock_check_post.return_value.execute.return_value = {"routeId": "route123"}
    mock_offer_operations.return_value.execute.return_value = {"id": "offer123", "userId": "user123", "createdAt": "now"}
    mock_score_operations.return_value.execute.return_value = None
    mock_score_operations.return_value.computed_score = 85  # Valor de prueba

    response = client.post("/rf004/posts/123/offers", json=mock_request_body, headers=mock_request_headers)

    assert response.status_code == 201
    assert response.json["data"]["id"] == "offer123"
    assert response.json["msg"] == "Offer created successfully with a score of " + str(mock_score_operations.return_value.computed_score)

# Test para `/rf004/ping`
def test_ping(client):
    response = client.get("/rf004/ping")
    assert response.status_code == 200
    assert response.data == b"pong"

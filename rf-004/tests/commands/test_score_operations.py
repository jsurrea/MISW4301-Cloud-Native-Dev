import pytest
import requests
from unittest.mock import patch, Mock
from src.commands.score_operations import ScoreOperations, CompensarScoreOperations
from src.errors.errors import BadRequest

###############################################################################
# TEST: ScoreOperations.execute() -> Éxito
###############################################################################
def test_score_operations_execute_success():
    """
    Caso exitoso:
    1) Se hace GET a /routes/{routeId} y retorna 200 con un JSON que incluye 'bagCost'.
    2) Se hace POST a /scores y retorna 200 con un array JSON, p. ej. [ { "score": 42 } ].
    3) Se verifica que el método retorne el JSON, y self.computed_score = 42.
    """
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # Simular respuesta exitosa al obtener la ruta
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "id": "routeXYZ",
            "bagCost": 75
        }

        # Simular respuesta exitosa al calcular el score
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = [
            {"score": 42}
        ]

        route_id = "routeXYZ"
        offer_info = {"id": "offer123"}
        offer_value = 100
        size = "MEDIUM"
        token = "Bearer valid_token"

        ops = ScoreOperations(route_id, offer_info, offer_value, size, token)
        result = ops.execute()

        # Verificar que el resultado sea el array con {"score": 42}
        assert result == [{"score": 42}]
        # Verificar que computed_score sea 42
        assert ops.computed_score == 42

        # Verificar llamadas a requests
        # 1) GET /routes/{routeXYZ}
        mock_get.assert_called_once()
        get_args, get_kwargs = mock_get.call_args
        assert route_id in get_args[0]  # La URL debe contener routeXYZ
        assert get_kwargs["headers"]["Authorization"] == token

        # 2) POST /scores
        mock_post.assert_called_once()
        post_args, post_kwargs = mock_post.call_args
        assert "/scores" in post_args[0]
        assert post_kwargs["headers"]["Authorization"] == token
        # Payload con [ { "offerId": "offer123", "offer": 100, "size": "MEDIUM", "bagCost": 75 } ]
        payload_sent = post_kwargs["json"]
        assert len(payload_sent) == 1
        assert payload_sent[0]["offerId"] == "offer123"
        assert payload_sent[0]["offer"] == 100
        assert payload_sent[0]["size"] == "MEDIUM"
        assert payload_sent[0]["bagCost"] == 75


###############################################################################
# TEST: ScoreOperations.execute() -> Falla al obtener la ruta
###############################################################################
def test_score_operations_route_error():
    """
    Se hace GET /routes/{routeId} y el microservicio retorna un status != 200
    => Debe lanzarse BadRequest con "Error al obtener el trayecto."
    """
    with patch('requests.get') as mock_get:
        mock_get.return_value.status_code = 404

        route_id = "routeXYZ"
        offer_info = {"id": "offer123"}
        offer_value = 50
        size = "SMALL"
        token = "Bearer valid_token"

        ops = ScoreOperations(route_id, offer_info, offer_value, size, token)
        with pytest.raises(BadRequest) as exc_info:
            ops.execute()

        assert "Error al obtener el trayecto." in exc_info.value.description


###############################################################################
# TEST: ScoreOperations.execute() -> Falla al calcular la utilidad
###############################################################################
def test_score_operations_score_error():
    """
    Se obtiene la ruta con éxito, pero al hacer POST /scores 
    el microservicio retorna un status != 200 => se lanza BadRequest
    """
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # GET /routes => 200 OK
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "id": "routeXYZ",
            "bagCost": 99
        }
        # POST /scores => 400 (error)
        mock_post.return_value.status_code = 400

        route_id = "routeXYZ"
        offer_info = {"id": "offerABC"}
        offer_value = 200
        size = "LARGE"
        token = "Bearer valid_token"

        ops = ScoreOperations(route_id, offer_info, offer_value, size, token)
        with pytest.raises(BadRequest) as exc_info:
            ops.execute()

        assert "Error al calcular la utilidad (score) de la oferta (RF-004)." in exc_info.value.description


###############################################################################
# TEST: CompensarScoreOperations.execute() -> Simple coverage
###############################################################################
def test_compensar_score_operations_execute():
    """
    La clase CompensarScoreOperations no hace nada (pass).
    Aun así, llamamos a execute() para cubrir la línea de código.
    """
    token = "Bearer valid_token"
    comp = CompensarScoreOperations("offer123", token)
    comp.execute()  # No debe lanzar excepción ni hacer nada

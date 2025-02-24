import pytest
import requests
from unittest.mock import patch, Mock
from datetime import datetime, timezone, timedelta

from src.commands.post_operations import CheckPostForOffer, CompensarPostCheck
from src.errors.errors import BadRequest, PreconditionFailed, Forbidden, Unauthorized, NotFound

###########################################################################
# TEST 1: Éxito
###########################################################################
def test_check_post_for_offer_success():
    """
    Escenario feliz:
    - Token presente y /users/me responde 200 con un userId distinto al owner
    - /posts/<id> responde 200 con un post que tiene expireAt > now, y userId != current_user
    - Se espera que retorne el post_info sin excepción
    """
    with patch('requests.get') as mock_get:
        # 1) Simular la llamada a /users/me
        mock_get.side_effect = [
            _mock_response(status=200, json_data={"id": "currentUser"}),  # /users/me
            _mock_response(status=200, json_data={
                "id": "postXYZ",
                "expireAt": _future_iso(1),
                "userId": "ownerXYZ"
            })  # /posts/<id>
        ]

        token = "Bearer valid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        post_info = check_post.execute()

        assert post_info["id"] == "postXYZ"
        assert post_info["expireAt"] is not None
        assert post_info["userId"] == "ownerXYZ"


###########################################################################
# TEST 2: Falta token => Forbidden
###########################################################################
def test_check_post_for_offer_no_token():
    token = None
    check_post = CheckPostForOffer("postXYZ", token)
    with pytest.raises(Forbidden) as exc_info:
        check_post.execute()

    assert "No se encontró token en la solicitud" in exc_info.value.description


###########################################################################
# TEST 3: /users/me => 401 => Unauthorized
###########################################################################
def test_check_post_for_offer_token_unauthorized():
    with patch('requests.get') as mock_get:
        # Simular /users/me => 401
        mock_get.return_value = _mock_response(status=401)

        token = "Bearer invalid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(Unauthorized) as exc_info:
            check_post.execute()
        
        assert "Token inválido o vencido (RF-004)." in exc_info.value.description


###########################################################################
# TEST 4: /users/me => distinto de 200 y 401 => Unauthorized
###########################################################################
@pytest.mark.parametrize("status_code", [403, 500, 302])
def test_check_post_for_offer_token_other_errors(status_code):
    with patch('requests.get') as mock_get:
        # Simular /users/me => algo distinto de 200 y 401
        mock_get.return_value = _mock_response(status=status_code)

        token = "Bearer maybe_valid"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(Unauthorized) as exc_info:
            check_post.execute()

        assert "Error verificando el token en /users/me" in exc_info.value.description


###########################################################################
# TEST 5: /posts/<id> => 404 => NotFound
###########################################################################
def test_check_post_for_offer_post_not_found():
    with patch('requests.get') as mock_get:
        # 1) /users/me => 200
        # 2) /posts/<id> => 404
        mock_get.side_effect = [
            _mock_response(status=200, json_data={"id": "currentUser"}),
            _mock_response(status=404)
        ]

        token = "Bearer valid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(NotFound) as exc_info:
            check_post.execute()
        
        assert "La publicación no existe (RF-004)." in exc_info.value.description


###########################################################################
# TEST 6: /posts/<id> => != 200 y != 404 => BadRequest
###########################################################################
def test_check_post_for_offer_post_error():
    with patch('requests.get') as mock_get:
        mock_get.side_effect = [
            _mock_response(status=200, json_data={"id": "currentUser"}),
            _mock_response(status=400)
        ]

        token = "Bearer valid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(BadRequest) as exc_info:
            check_post.execute()

        assert "Error al consultar la publicación (RF-004)." in exc_info.value.description


###########################################################################
# TEST 7: La publicación no tiene expireAt => PreconditionFailed
###########################################################################
def test_check_post_for_offer_no_expireat():
    with patch('requests.get') as mock_get:
        mock_get.side_effect = [
            _mock_response(status=200, json_data={"id": "user123"}),
            _mock_response(status=200, json_data={
                "id": "postXYZ",
                # no expireAt
                "userId": "ownerXYZ"
            })
        ]

        token = "Bearer valid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(PreconditionFailed) as exc_info:
            check_post.execute()

        assert "La publicación no tiene fecha de expiración" in exc_info.value.description


###########################################################################
# TEST 8: La publicación está expirada => PreconditionFailed
###########################################################################
def test_check_post_for_offer_expired():
    with patch('requests.get') as mock_get:
        mock_get.side_effect = [
            _mock_response(status=200, json_data={"id": "userABC"}),
            _mock_response(status=200, json_data={
                "id": "postXYZ",
                "expireAt": _past_iso(1),  # 1 día en el pasado
                "userId": "ownerXYZ"
            })
        ]

        token = "Bearer valid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(PreconditionFailed) as exc_info:
            check_post.execute()

        assert "La publicación ya expiró (RF-004)." in exc_info.value.description


###########################################################################
# TEST 9: El usuario actual es el dueño => PreconditionFailed
###########################################################################
def test_check_post_for_offer_same_owner():
    with patch('requests.get') as mock_get:
        mock_get.side_effect = [
            # /users/me => 200, userId = "ownerXYZ"
            _mock_response(status=200, json_data={"id": "ownerXYZ"}),
            # /posts/<id> => 200
            _mock_response(status=200, json_data={
                "id": "postXYZ",
                "expireAt": _future_iso(2),
                "userId": "ownerXYZ"
            })
        ]

        token = "Bearer valid_token"
        check_post = CheckPostForOffer("postXYZ", token)
        with pytest.raises(PreconditionFailed) as exc_info:
            check_post.execute()

        assert "No puedes ofertar en tu propia publicación (RF-004)." in exc_info.value.description


###########################################################################
# TEST 10: CompensarPostCheck no hace nada
###########################################################################
def test_compensar_post_check_execute():
    """
    Se llama a CompensarPostCheck().execute() y no debe hacer nada.
    """
    comp = CompensarPostCheck()
    comp.execute()  # Simple coverage
    # No hay asserts, se busca sólo cubrir la línea de código 'pass'


###########################################################################
# Helpers
###########################################################################
def _mock_response(status=200, json_data=None):
    """
    Crea un mock de respuesta de requests con un status_code y un .json() custom.
    """
    mock_resp = Mock()
    mock_resp.status_code = status
    mock_resp.json.return_value = json_data or {}
    return mock_resp


def _future_iso(days):
    """Devuelve una fecha en el futuro en formato ISO."""
    now = datetime.now(timezone.utc)
    future = now + timedelta(days=days)
    return future.isoformat(timespec="milliseconds") + "Z"


def _past_iso(days):
    """Devuelve una fecha en el pasado en formato ISO."""
    now = datetime.now(timezone.utc)
    past = now - timedelta(days=days)
    return past.isoformat(timespec="milliseconds") + "Z"

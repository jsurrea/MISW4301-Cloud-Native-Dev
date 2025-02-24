import pytest
import requests
from unittest.mock import patch, Mock
from src.commands.offer_operations import OfferOperations, CompensarOfferOperations
from src.errors.errors import BadRequest

###############################################################################
# TEST: OfferOperations.execute() -> Éxito
###############################################################################
def test_offer_operations_execute_success():
    """
    Escenario feliz: 
    - Se envían todos los campos obligatorios.
    - El microservicio de offers responde con status 201 y JSON con la oferta creada.
    - Se espera que la función retorne el JSON y guarde created_offer_id.
    """
    with patch('requests.post') as mock_post:
        # Configurar el mock de requests.post para retornar un 201 con un JSON simulado
        mock_post.return_value.status_code = 201
        mock_post.return_value.json.return_value = {
            "id": "offer123",
            "userId": "userABC",
            "postId": "postXYZ",
            "createdAt": "2025-06-01T10:00:00Z"
        }

        # Construir los datos de la oferta
        data_package = {
            "postId": "postXYZ",
            "description": "Paquete delicado",
            "size": "MEDIUM",
            "fragile": True,
            "offer": 100
        }
        token = "Bearer valid_token"

        ops = OfferOperations(data_package, token)
        result = ops.execute()

        # Verificar resultado
        assert result == {
            "id": "offer123",
            "userId": "userABC",
            "postId": "postXYZ",
            "createdAt": "2025-06-01T10:00:00Z"
        }
        assert ops.created_offer_id == "offer123"

        # Verificar que se llamó a requests.post con la URL y payload correctos
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert "/offers" in args[0]  # La URL debe contener '/offers'
        assert kwargs["json"] == data_package
        assert kwargs["headers"]["Authorization"] == "Bearer valid_token"


###############################################################################
# TEST: OfferOperations.execute() -> Falta campo requerido
###############################################################################
@pytest.mark.parametrize("missing_field", ["postId", "description", "size", "fragile", "offer"])
def test_offer_operations_missing_field(missing_field):
    """
    Si falta alguno de los campos obligatorios, se espera un BadRequest.
    """
    data_package = {
        "postId": "postXYZ",
        "description": "Paquete grande",
        "size": "LARGE",
        "fragile": True,
        "offer": 120
    }
    # Eliminar el campo que estamos probando
    del data_package[missing_field]

    token = "Bearer valid_token"
    ops = OfferOperations(data_package, token)

    with pytest.raises(BadRequest) as exc_info:
        ops.execute()

    assert f"Falta el campo '{missing_field}'" in exc_info.value.description


###############################################################################
# TEST: OfferOperations.execute() -> Error en el microservicio /offers
###############################################################################
def test_offer_operations_service_error():
    """
    Se envían los campos, pero el microservicio /offers responde con un status != 201.
    Se espera que se lance BadRequest.
    """
    with patch('requests.post') as mock_post:
        mock_post.return_value.status_code = 400  # o 500, etc.

        data_package = {
            "postId": "postXYZ",
            "description": "Paquete mediano",
            "size": "MEDIUM",
            "fragile": False,
            "offer": 50
        }
        token = "Bearer valid_token"

        ops = OfferOperations(data_package, token)

        with pytest.raises(BadRequest) as exc_info:
            ops.execute()

        assert "Error al crear la oferta" in exc_info.value.description


###############################################################################
# TEST: CompensarOfferOperations.execute() -> Éxito en compensación
###############################################################################
def test_compensar_offer_operations_execute_success():
    """
    Escenario en el que se elimina la oferta exitosamente (status 200 o 204).
    """
    with patch('requests.delete') as mock_delete:
        # Configurar el mock para simular una eliminación exitosa (200 o 204)
        mock_delete.return_value.status_code = 200

        token = "Bearer valid_token"
        comp = CompensarOfferOperations("offer123", token)
        comp.execute()

        mock_delete.assert_called_once()
        args, kwargs = mock_delete.call_args
        assert "offer123" in args[0]  # URL debe contener /offers/offer123
        assert kwargs["headers"]["Authorization"] == "Bearer valid_token"


###############################################################################
# TEST: CompensarOfferOperations.execute() -> Falla en compensación
###############################################################################
def test_compensar_offer_operations_execute_failure():
    """
    Si el microservicio de offers responde con un status != 200/204,
    se espera un BadRequest.
    """
    with patch('requests.delete') as mock_delete:
        mock_delete.return_value.status_code = 400

        token = "Bearer valid_token"
        comp = CompensarOfferOperations("offer123", token)

        with pytest.raises(BadRequest) as exc_info:
            comp.execute()

        assert "Error en la compensación de la oferta" in exc_info.value.description


###############################################################################
# TEST: CompensarOfferOperations.execute() -> No offer_id
###############################################################################
def test_compensar_offer_operations_no_offer_id():
    """
    Si offer_id es None, se cumple la rama 'if not self.offer_id: return'
    y no se llama a requests.delete. 
    Simplemente se retorna sin error, cubriendo esa línea de código.
    """
    with patch('requests.delete') as mock_delete:
        token = "Bearer valid_token"
        comp = CompensarOfferOperations(None, token)
        comp.execute()

        # requests.delete NO debe haberse llamado
        mock_delete.assert_not_called()
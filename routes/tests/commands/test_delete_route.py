import pytest
from datetime import datetime
from src.commands.delete_route import DeleteRoute
from src.models import Route
from src.errors import BadRequest, Unauthorized, Forbidden, NotFound
from unittest.mock import Mock, patch

# Mock de la respuesta HTTP para validar el token
def mock_validate_token(token):
    if token == "valid_token":
        return Mock(status_code=200)
    else:
        return Mock(status_code=401)

# Prueba de eliminación exitosa de un trayecto por ID
def test_delete_route_success(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.delete_route.Session", autospec=True)
    
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Crear trayectos de ejemplo con diferentes datos
    routes = [
        Route(
            flightId="UA120",
            sourceAirportCode="JFK",
            sourceCountry="United States",
            destinyAirportCode="LHR",
            destinyCountry="United Kingdom",
            bagCost=50.0,
            plannedStartDate=datetime.fromisoformat("2025-02-07T04:17:05.981Z".rstrip("Z")).date(),
            plannedEndDate=datetime.fromisoformat("2025-02-15T04:17:05.981Z".rstrip("Z")).date()
        ),
        Route(
            flightId="UA121",
            sourceAirportCode="LAX",
            sourceCountry="United States",
            destinyAirportCode="CDG",
            destinyCountry="France",
            bagCost=70.0,
            plannedStartDate=datetime.fromisoformat("2025-02-07T04:17:05.981Z".rstrip("Z")).date(),
            plannedEndDate=datetime.fromisoformat("2025-02-15T04:17:05.981Z".rstrip("Z")).date()
        )
    ]

    routes[0].id = "550e8400-e29b-41d4-a716-446655440000"
    routes[1].id = "f47ac10b-58cc-4372-a567-0e02b2c3d479"

    # Mock de la consulta de los trayectos
    mock_query = Mock()
    mock_query.filter.return_value.first.return_value = routes[0]  # Solo devuelve el trayecto con id objetivo
    mock_session.return_value.query.return_value = mock_query

    # Eliminar el trayecto por uuid llave primaria
    result = DeleteRoute("550e8400-e29b-41d4-a716-446655440000", "Bearer valid_token").execute()

    # Verificar que se haya eliminado el trayecto correctamente
    mock_session.return_value.query.assert_called_once_with(Route)
    mock_query.filter.return_value.first.assert_called_once()
    mock_session.return_value.delete.assert_called_once()
    mock_session.return_value.commit.assert_called_once()
    mock_session.return_value.close.assert_called_once()

    assert result['msg'] == "el trayecto fue eliminado"

# Prueba de validación de token inválido
def test_delete_route_invalid_token(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("invalid_token"))

    # Verificar que se lance una excepción de Unauthorized
    with pytest.raises(Unauthorized):
        DeleteRoute("550e8400-e29b-41d4-a716-446655440000", "Bearer invalid_token").execute()

# Prueba de consulta fallida por ID de trayecto no encontrado
def test_delete_route_not_found(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.delete_route.Session", autospec=True)
    
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Mock de la consulta de los trayectos
    mock_query = Mock()
    mock_query.filter.return_value.first.return_value = None  # No devuelve ningún trayecto
    mock_session.return_value.query.return_value = mock_query

    # Verificar que se lance una excepción de NotFound
    with pytest.raises(NotFound):
        DeleteRoute("550e8400-e29b-41d4-a716-446655440000", "Bearer valid_token").execute()

# Prueba de consulta fallida por ID de trayecto (UUID inválido)
def test_delete_route_invalid_id(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Verificar que se lance una excepción de BadRequest
    with pytest.raises(BadRequest):
        DeleteRoute("invalid_id", "Bearer valid_token").execute()

# Prueba de validación de token no presente
def test_delete_route_missing_token():
    # Verificar que se lance una excepción de Forbidden
    with pytest.raises(Forbidden):
        DeleteRoute("550e8400-e29b-41d4-a716-446655440000", None).execute()

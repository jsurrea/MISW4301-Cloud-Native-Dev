import pytest
from datetime import datetime
from src.commands.get_route import GetRoute
from src.models import Route
from src.errors import BadRequest, Unauthorized, Forbidden, NotFound
from unittest.mock import Mock, patch

# Mock de la respuesta HTTP para validar el token
def mock_validate_token(token):
    if token == "valid_token":
        return Mock(status_code=200)
    else:
        return Mock(status_code=401)

# Prueba de consulta exitosa por ID de trayecto (UUID válido)
def test_get_route_success(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.get_route.Session", autospec=True)
    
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

    # Filtrar los trayectos por uuid llave primaria
    result = GetRoute("550e8400-e29b-41d4-a716-446655440000", "Bearer valid_token").execute()

    # Verificar que se hayan filtrado los trayectos correctamente
    mock_session.return_value.query.assert_called_once_with(Route)
    mock_query.filter.return_value.first.assert_called_once()

    assert result["flightId"] == "UA120"
    assert result["sourceAirportCode"] == "JFK"
    assert result["sourceCountry"] == "United States"
    assert result["destinyAirportCode"] == "LHR"
    assert result["destinyCountry"] == "United Kingdom"
    assert result["bagCost"] == 50.0
    assert "plannedStartDate" in result
    assert "plannedEndDate" in result
    assert "createdAt" in result

# Prueba de consulta fallida por ID de trayecto no encontrado
def test_get_route_not_found(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.get_route.Session", autospec=True)
    
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Mock de la consulta de el trayecto
    mock_query = Mock()
    mock_query.filter.return_value.first.return_value = None  # No se encuentra el trayecto
    mock_session.return_value.query.return_value = mock_query  # Mock del contexto 'with'

    # Consultar el trayecto por ID
    with pytest.raises(NotFound) as exc:
        GetRoute("00000000-0000-0000-0000-000000000000", "Bearer valid_token").execute()

# Prueba de consulta fallida por ID de trayecto (UUID inválido)
def test_get_route_invalid_id(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Consultar el trayecto con un ID inválido
    with pytest.raises(BadRequest) as exc:
        GetRoute("invalid_id", "Bearer valid_token").execute()

# Prueba de validación de token inválido
def test_get_route_invalid_token(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("invalid_token"))

    # Verificar que se lance una excepción de Unauthorized
    with pytest.raises(Unauthorized):
        GetRoute("00000000-0000-0000-0000-000000000000", "Bearer invalid_token").execute()

# Prueba de validación de token no presente
def test_get_route_missing_token():
    # Verificar que se lance una excepción de Forbidden
    with pytest.raises(Forbidden):
        GetRoute("00000000-0000-0000-0000-000000000000", None).execute()



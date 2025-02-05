import pytest
from datetime import datetime
from src.commands.filter_routes import FilterRoutes
from src.models import Route
from src.errors import BadRequest, Unauthorized, Forbidden
from unittest.mock import Mock, patch

# Mock de la respuesta HTTP para validar el token
def mock_validate_token(token):
    if token == "valid_token":
        return Mock(status_code=200)
    else:
        return Mock(status_code=401)

# Prueba de filtrado exitoso de trayectos por flightId
def test_filter_routes_success(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.filter_routes.Session", autospec=True)
    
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

    # Mock de la consulta de los trayectos
    mock_query = Mock()
    mock_query.filter.return_value.all.return_value = [routes[0]]  # Solo devuelve el trayecto con flightId "UA120"
    mock_session.return_value.query.return_value = mock_query

    # Filtrar los trayectos por flightId
    result = FilterRoutes("UA120", "Bearer valid_token").execute()

    # Verificar que se hayan filtrado los trayectos correctamente
    mock_session.return_value.query.assert_called_once_with(Route)
    mock_query.filter.return_value.all.assert_called_once()

    assert len(result) == 1  # Solo debe haber una ruta con flightId "UA120"
    assert result[0]["flightId"] == "UA120"
    assert all("id" in route for route in result)
    assert all("createdAt" in route for route in result)


# Prueba de filtrado exitoso de todas los trayectos
def test_filter_routes_all_success(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.filter_routes.Session", autospec=True)
    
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

    # Mock de la consulta de los trayectos
    mock_query = Mock()
    mock_query.all.return_value = routes  # Devuelve todas los trayectos
    mock_session.return_value.query.return_value = mock_query

    # Filtrar todas los trayectos
    result = FilterRoutes(None, "Bearer valid_token").execute()

    # Verificar que se hayan filtrado los trayectos correctamente
    mock_session.return_value.query.assert_called_once_with(Route)
    mock_query.all.assert_called_once()

    assert len(result) == 2  # Debe devolver todas los trayectos
    assert all("id" in route for route in result)
    assert all("createdAt" in route for route in result)

# Prueba de validación de token inválido
def test_filter_routes_invalid_token(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("invalid_token"))

    # Verificar que se lance una excepción de Unauthorized
    with pytest.raises(Unauthorized):
        FilterRoutes("UA120", "Bearer invalid_token").execute()

# Prueba de formato incorrecto del parámetro de búsqueda
def test_filter_routes_bad_request(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Verificar que se lance una excepción de BadRequest
    with pytest.raises(BadRequest):
        FilterRoutes("", "Bearer valid_token").execute()

# Prueba de token no presente en la solicitud
def test_filter_routes_forbidden(mocker):
    # Verificar que se lance una excepción de Forbidden
    with pytest.raises(Forbidden):
        FilterRoutes("UA120", None).execute()

# Prueba de token no presente en la solicitud al filtrar todas los trayectos
def test_filter_routes_all_forbidden(mocker):
    # Verificar que se lance una excepción de Forbidden
    with pytest.raises(Forbidden):
        FilterRoutes(None, None).execute()
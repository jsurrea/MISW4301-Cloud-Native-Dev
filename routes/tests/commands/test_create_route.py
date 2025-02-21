import pytest
from datetime import datetime, timezone, timedelta
from sqlalchemy.exc import IntegrityError
from src.commands.create_route import CreateRoute
from src.models import Route
from src.errors import BadRequest, PreconditionFailed, Unauthorized, Forbidden
from unittest.mock import Mock, patch

now = datetime.now(timezone.utc)

# Mock de la respuesta HTTP para validar el token
def mock_validate_token(token):
    if token == "valid_token":
        return Mock(status_code=200)
    else:
        return Mock(status_code=401)

# Prueba de creación exitosa de un trayecto
def test_create_route_success(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.create_route.Session", autospec=True)
    
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Datos de el trayecto
    route_data = {
        "flightId": "UA120",
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z",
        "plannedEndDate": (now + timedelta(days=8)).isoformat(timespec="milliseconds") + "Z"
        "token": "Bearer valid_token"
    }

    print(route_data["plannedStartDate"])

    # Crear el trayecto
    result = CreateRoute(**route_data).execute()

    # Verificar que se haya creado el trayecto correctamente
    mock_session.return_value.add.assert_called_once()
    mock_session.return_value.commit.assert_called_once()
    mock_session.return_value.close.assert_called_once()

    assert "id" in result
    assert "createdAt" in result

# Prueba de validación de token inválido
def test_create_route_invalid_token(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("invalid_token"))

    # Datos de el trayecto
    route_data = {
        "flightId": "UA120",
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z",
        "plannedEndDate": (now + timedelta(days=8)).isoformat(timespec="milliseconds") + "Z"
        "token": "Bearer invalid_token"
    }

    # Verificar que se lance una excepción de Unauthorized
    with pytest.raises(Unauthorized):
        CreateRoute(**route_data).execute()

# Prueba de campos obligatorios faltantes
def test_create_route_missing_fields(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Datos de el trayecto con campos faltantes
    route_data = {
        "flightId": None,
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z",
        "plannedEndDate": (now + timedelta(days=8)).isoformat(timespec="milliseconds") + "Z"
        "token": "Bearer valid_token"
    }

    # Verificar que se lance una excepción de BadRequest
    with pytest.raises(BadRequest):
        CreateRoute(**route_data).execute()

# Prueba de formato de fecha inválido
def test_create_route_invalid_date_format(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Datos de el trayecto con formato de fecha inválido
    route_data = {
        "flightId": "UA120",
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": "2125-03-15 10:00:00Z",  # Formato inválido
        "plannedEndDate": "2125-02-15T04:17:05.981Z",
        "token": "Bearer valid_token"
    }

    # Verificar que se lance una excepción de PreconditionFailed
    with pytest.raises(PreconditionFailed) as exc_info:
        CreateRoute(**route_data).execute()

# Prueba de fechas inválidas (start >= end)
def test_create_route_invalid_dates(mocker):
    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Datos de el trayecto con fechas inválidas
    route_data = {
        "flightId": "UA120",
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": (now + timedelta(days=8)).isoformat(timespec="milliseconds") + "Z",
        "plannedEndDate": (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z"
        "token": "Bearer valid_token"
    }

    # Verificar que se lance una excepción de PreconditionFailed
    with pytest.raises(PreconditionFailed):
        CreateRoute(**route_data).execute()

# Prueba de duplicación de flightId
def test_create_route_duplicate_flightId(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.create_route.Session", autospec=True)
    mock_session.return_value.commit.side_effect = IntegrityError("Duplicate entry", "Some SQL query", None)

    # Mock de la validación del token
    mocker.patch("requests.get", return_value=mock_validate_token("valid_token"))

    # Datos de el trayecto
    route_data = {
        "flightId": "UA120",
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z",
        "plannedEndDate": (now + timedelta(days=8)).isoformat(timespec="milliseconds") + "Z"
        "token": "Bearer valid_token"
    }

    # Verificar que se lance una excepción de PreconditionFailed
    with pytest.raises(PreconditionFailed):
        CreateRoute(**route_data).execute()

# Prueba cuando no hay token
def test_create_route_no_token(mocker):
    # Datos de el trayecto sin token
    route_data = {
        "flightId": "UA120",
        "sourceAirportCode": "JFK",
        "sourceCountry": "United States",
        "destinyAirportCode": "LHR",
        "destinyCountry": "United Kingdom",
        "bagCost": 50.0,
        "plannedStartDate": (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z",
        "plannedEndDate": (now + timedelta(days=8)).isoformat(timespec="milliseconds") + "Z"
        "token": None  # Sin token
    }

    # Verificar que se lance una excepción de Forbidden
    with pytest.raises(Forbidden) as exc_info:
        CreateRoute(**route_data).execute()

    # Verificar el mensaje de error
    assert "Token no presente en la solicitud" in str(exc_info.value.description)

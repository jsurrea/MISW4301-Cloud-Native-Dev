import pytest
import requests
from unittest.mock import patch, Mock
from src.commands.route_operations import RouteOperations, CompensarRouteOperations
from src.errors.errors import BadRequest, Forbidden, Unauthorized, PreconditionFailed

# Mock de las variables de entorno
users_path = "http://localhost:3000"
routes_path = "http://localhost:3002"

# Prueba de creación de ruta exitosa
def test_route_operations_execute_success():
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # Configurar el mock para la validación del token
        mock_get.return_value.status_code = 200

        # Configurar el mock para la creación de la ruta
        mock_post.return_value.status_code = 201
        mock_post.return_value.json.return_value = {"id": "route123", "createdAt": "2023-01-01T00:00:00Z"}

        data_routes = {"flightId": "flight123", "plannedStartDate": "2023-12-31T00:00:00Z", "plannedEndDate": "2024-01-01T00:00:00Z"}
        token = "Bearer valid_token"

        route_ops = RouteOperations(data_routes, token)
        result = route_ops.execute()

        assert result == {"id": "route123", "createdAt": "2023-01-01T00:00:00Z", "flightId": "flight123", "plannedStartDate": "2023-12-31T00:00:00Z", "plannedEndDate": "2024-01-01T00:00:00Z"}
        assert route_ops.created_route_id == "route123"

# Prueba de token no presente
def test_route_operations_token_not_present():
    data_routes = {"flightId": "flight123"}
    token = None

    route_ops = RouteOperations(data_routes, token)

    with pytest.raises(Forbidden) as exc_info:
        route_ops.execute()
    
    assert exc_info.value.description == "Token no presente en la solicitud"

# Prueba de token inválido o vencido
def test_route_operations_invalid_token():
    with patch('requests.get') as mock_get:
        # Configurar el mock para simular un token inválido
        mock_get.return_value.status_code = 401

        data_routes = {"flightId": "flight123"}
        token = "Bearer invalid_token"

        route_ops = RouteOperations(data_routes, token)

        with pytest.raises(Unauthorized) as exc_info:
            route_ops.execute()
        
        assert exc_info.value.description == "Token inválido o vencido"

# Prueba de ruta ya existente
def test_route_operations_existing_route():
    with patch('requests.get') as mock_get:
        # Configurar el mock para simular que la ruta ya existe
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [{"id": "existing_route"}]

        data_routes = {"flightId": "flight123"}
        token = "Bearer valid_token"

        route_ops = RouteOperations(data_routes, token)
        result = route_ops.execute()

        assert result == {"id": "existing_route"}

def test_route_operations_invalid_dates():
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # Mock para la validación del token
        mock_get.return_value.status_code = 200

        # Mock para la verificación de rutas existentes
        mock_get.return_value.json.return_value = []

        # Mock para la creación de la ruta (simular error 412)
        mock_post.return_value.status_code = 412

        data_routes = {"flightId": "flight123", "plannedStartDate": "2022-12-31T00:00:00Z", "plannedEndDate": "2023-01-01T00:00:00Z"}
        token = "Bearer valid_token"

        route_ops = RouteOperations(data_routes, token)

        with pytest.raises(PreconditionFailed) as exc_info:
            route_ops.execute()
        
        assert exc_info.value.description == "Las fechas del trayecto no son válidas"

def test_route_operations_missing_fields():
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # Mock para la validación del token
        mock_get.return_value.status_code = 200

        # Mock para la verificación de rutas existentes
        mock_get.return_value.json.return_value = []

        # Mock para la creación de la ruta (simular error 400)
        mock_post.return_value.status_code = 400

        data_routes = {"flightId": "flight123"}  # Faltan plannedStartDate y plannedEndDate
        token = "Bearer valid_token"

        route_ops = RouteOperations(data_routes, token)

        with pytest.raises(BadRequest) as exc_info:
            route_ops.execute()
        
        assert exc_info.value.description == "Algunos campos faltan o no tienen el formato adecuado"

# Prueba de compensación exitosa
def test_compensar_route_operations_execute_success():
    with patch('requests.delete') as mock_delete:
        # Configurar el mock para la eliminación de la ruta
        mock_delete.return_value.status_code = 204

        compensar_ops = CompensarRouteOperations("route123", "Bearer valid_token")
        compensar_ops.execute()

        mock_delete.assert_called_once_with(f"{routes_path}/routes/route123", headers={"Authorization": "Bearer valid_token"})

# Prueba de error en la compensación
def test_compensar_route_operations_execute_failure():
    with patch('requests.delete') as mock_delete:
        # Configurar el mock para simular un error en la eliminación
        mock_delete.return_value.status_code = 400

        compensar_ops = CompensarRouteOperations("route123", "Bearer valid_token")

        with pytest.raises(BadRequest) as exc_info:
            compensar_ops.execute()
        
        assert exc_info.value.description == "Error en la compensación"
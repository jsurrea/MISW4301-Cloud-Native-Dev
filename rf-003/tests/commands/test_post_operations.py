import pytest
import requests
from unittest.mock import patch, Mock
from datetime import datetime, timedelta, timezone
from src.commands.post_operations import PostOperations, CompensarPostOperations
from src.errors.errors import BadRequest, PreconditionFailed

# Mock de las variables de entorno
posts_path = "http://localhost:3001"

# Prueba de creación de publicación exitosa
def test_post_operations_execute_success():
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # Configurar el mock para la verificación de publicaciones existentes
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = []

        # Configurar el mock para la creación de la publicación
        mock_post.return_value.status_code = 201
        mock_post.return_value.json.return_value = {"id": "post123"}

        # Fechas dinámicas
        now = datetime.now(timezone.utc)
        expire_at = (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z"
        planned_start_date = (now + timedelta(days=2)).isoformat(timespec="milliseconds") + "Z"

        data_posts = {"expireAt": expire_at}
        route = {"id": "route123", "plannedStartDate": planned_start_date}
        token = "Bearer valid_token"

        post_ops = PostOperations(data_posts, route, token)
        result = post_ops.execute()

        assert result == {"id": "post123"}
        assert post_ops.created_post_id == "post123"

# Prueba de publicación ya existente
def test_post_operations_existing_post():
    with patch('requests.get') as mock_get:
        # Configurar el mock para simular que ya existe una publicación
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [{"id": "existing_post"}]

        # Fechas dinámicas
        now = datetime.now(timezone.utc)
        expire_at = (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z"
        planned_start_date = (now + timedelta(days=2)).isoformat(timespec="milliseconds") + "Z"

        data_posts = {"expireAt": expire_at}
        route = {"id": "route123", "plannedStartDate": planned_start_date}
        token = "Bearer valid_token"

        post_ops = PostOperations(data_posts, route, token)

        with pytest.raises(PreconditionFailed) as exc_info:
            post_ops.execute()
        
        assert exc_info.value.description == "El usuario ya tiene una publicación para la misma fecha"

# Prueba de fecha de expiración inválida
def test_post_operations_invalid_expire_date():
    with patch('requests.get') as mock_get:
        # Configurar el mock para simular que no hay publicaciones existentes
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = []

        # Fechas dinámicas inválidas (expire_at es anterior a now)
        now = datetime.now(timezone.utc)
        expire_at = (now - timedelta(days=1)).isoformat(timespec="milliseconds") + "Z"
        planned_start_date = (now + timedelta(days=2)).isoformat(timespec="milliseconds") + "Z"

        data_posts = {"expireAt": expire_at}
        route = {"id": "route123", "plannedStartDate": planned_start_date}
        token = "Bearer valid_token"

        post_ops = PostOperations(data_posts, route, token)

        with pytest.raises(PreconditionFailed) as exc_info:
            post_ops.execute()
        
        assert exc_info.value.description == "La fecha expiración no es válida"

# Prueba de error al crear la publicación
def test_post_operations_create_failure():
    with patch('requests.get') as mock_get, patch('requests.post') as mock_post:
        # Configurar el mock para la verificación de publicaciones existentes
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = []

        # Configurar el mock para simular un error al crear la publicación
        mock_post.return_value.status_code = 400

        # Fechas dinámicas
        now = datetime.now(timezone.utc)
        expire_at = (now + timedelta(days=1)).isoformat(timespec="milliseconds") + "Z"
        planned_start_date = (now + timedelta(days=2)).isoformat(timespec="milliseconds") + "Z"

        data_posts = {"expireAt": expire_at}
        route = {"id": "route123", "plannedStartDate": planned_start_date}
        token = "Bearer valid_token"

        post_ops = PostOperations(data_posts, route, token)

        with pytest.raises(BadRequest):
            post_ops.execute()

# Prueba de compensación exitosa
def test_compensar_post_operations_execute_success():
    with patch('requests.delete') as mock_delete:
        # Configurar el mock para la eliminación de la publicación
        mock_delete.return_value.status_code = 204

        compensar_ops = CompensarPostOperations("post123", "Bearer valid_token")
        compensar_ops.execute()

        mock_delete.assert_called_once_with(f"{posts_path}/posts/post123", headers={"Authorization": "Bearer valid_token"})

# Prueba de error en la compensación
def test_compensar_post_operations_execute_failure():
    with patch('requests.delete') as mock_delete:
        # Configurar el mock para simular un error en la eliminación
        mock_delete.return_value.status_code = 400

        compensar_ops = CompensarPostOperations("post123", "Bearer valid_token")

        with pytest.raises(BadRequest) as exc_info:
            compensar_ops.execute()
        
        assert exc_info.value.description == "Error en la compensación"
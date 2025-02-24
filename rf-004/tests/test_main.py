import pytest
from flask import Flask, jsonify
from unittest.mock import patch, Mock
from src.errors.errors import BadRequest
from src.blueprints.rf_004 import rf_004_blueprint
import os

# Prueba de la configuración de la aplicación
def test_app_configuration():
    # Mockear las variables de entorno usando patch.dict
    with patch.dict('os.environ', {
        'ENV': 'development',
        'USERS_PATH': 'http://localhost:3000',
        'POSTS_PATH': 'http://localhost:3001',
        'ROUTES_PATH': 'http://localhost:3002',
        'OFFERS_PATH': 'http://localhost:3003',
        'SCORES_PATH': 'http://localhost:3004'
    }):
        from src.main import app  # Importar la aplicación después de mockear las variables de entorno

        # Verificar que la aplicación es una instancia de Flask
        assert isinstance(app, Flask)

        # Verificar que el blueprint está registrado
        assert 'rf-004' in app.blueprints

# Prueba del manejo de errores (ApiError)
def test_handle_exception():
    # Mockear las variables de entorno usando patch.dict
    with patch.dict('os.environ', {
        'ENV': 'development',
        'USERS_PATH': 'http://localhost:3000',
        'POSTS_PATH': 'http://localhost:3001',
        'ROUTES_PATH': 'http://localhost:3002',
        'OFFERS_PATH': 'http://localhost:3003',
        'SCORES_PATH': 'http://localhost:3004'
    }):
        from src.main import app, handle_exception

        # Crear un contexto de aplicación
        with app.test_request_context():
            # Crear un error ApiError simulado
            error = BadRequest()

            # Llamar al manejador de errores
            response = handle_exception(error)

            # Verificar la respuesta
            assert response[1] == 400  # Código de estado
            assert response[0].json == {"msg": "Bad Request"}

# Prueba de las variables de entorno
def test_env_variables():
    # Mockear las variables de entorno usando patch.dict
    with patch.dict('os.environ', {
        'ENV': 'development',
        'USERS_PATH': 'http://localhost:3000',
        'POSTS_PATH': 'http://localhost:3001',
        'ROUTES_PATH': 'http://localhost:3002',
        'OFFERS_PATH': 'http://localhost:3003',
        'SCORES_PATH': 'http://localhost:3004'
    }):
        from src.main import app

        # Verificar que las variables de entorno están configuradas correctamente
        assert os.environ['ENV'] == 'development'
        assert os.environ['USERS_PATH'] == 'http://localhost:3000'
        assert os.environ['POSTS_PATH'] == 'http://localhost:3001'
        assert os.environ['ROUTES_PATH'] == 'http://localhost:3002'
        assert os.environ['OFFERS_PATH'] == 'http://localhost:3003'
        assert os.environ['SCORES_PATH'] == 'http://localhost:3004'
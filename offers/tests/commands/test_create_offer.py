import pytest
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError
from src.commands.create_offer import CreateOffer
from src.models import Offer, SizeEnum
from src.errors import BadRequest, PreconditionFailed
from unittest.mock import Mock, patch

# Prueba de creación exitosa de una oferta
def test_create_offer_success(mocker):
    # Mock de la sesión de la base de datos
    mock_session = mocker.patch("src.commands.create_offer.Session", autospec=True)
    
    # Datos de la oferta válida
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "SMALL",  # Se espera que el valor sea una cadena válida ('LARGE', 'MEDIUM' o 'SMALL')
        "fragile": False,
        "offer": 432
    }
    
    result = CreateOffer(**offer_data).execute()
    
    # Verificar que se hayan llamado los métodos de la sesión correctamente
    mock_session.return_value.add.assert_called_once()
    mock_session.return_value.commit.assert_called_once()
    mock_session.return_value.close.assert_called_once()
    
    # Verificar que la respuesta contenga id y createdAt
    assert "id" in result
    assert "userId" in result
    assert "createdAt" in result

# Prueba de campos obligatorios faltantes
def test_create_offer_missing_fields(mocker):
    # Datos de la oferta con userId faltante (None)
    offer_data = {
        "userId": None,
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "SMALL",
        "fragile": False,
        "offer": 432
    }
    
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

# Campos y datos de ejemplo para la oferta
required_fields = {
    "userId": "9b1c4301-e093-4f2b-8f56-10016ee39335",
    "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
    "description": "nam repellendus aliquid",
    "size": "SMALL",
    "fragile": False,
    "offer": 432
}

# Parametrización para verificar cada campo obligatorio faltante
@pytest.mark.parametrize("missing_field", required_fields.keys())
def test_create_offer_missing_fields(missing_field):
    # Copia de los datos de la oferta
    offer_data = required_fields.copy()
    
    # Elimina el campo que estamos probando
    offer_data[missing_field] = None
    
    # Verifica que lanzar una excepción BadRequest
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

# Prueba de formato de postId inválido (contiene espacios)
def test_create_offer_invalid_postId(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "invalid id",  # Contiene espacios, lo que no es aceptado
        "description": "nam repellendus aliquid",
        "size": "SMALL",
        "fragile": False,
        "offer": 432
    }
    
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

# Prueba de descripción demasiado larga (más de 140 caracteres)
def test_create_offer_description_too_long(mocker):
    long_description = "a" * 141  # 141 caracteres
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": long_description,
        "size": "SMALL",
        "fragile": False,
        "offer": 432
    }
    
    with pytest.raises(PreconditionFailed):
        CreateOffer(**offer_data).execute()

# Prueba de tamaño inválido (size no es uno de los valores permitidos)
def test_create_offer_invalid_size(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "EXTRA_LARGE",  # Valor no permitido
        "fragile": False,
        "offer": 432
    }
    
    with pytest.raises(PreconditionFailed):
        CreateOffer(**offer_data).execute()

# Prueba de valor negativo en el campo offer
def test_create_offer_negative_offer(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "SMALL",
        "fragile": False,
        "offer": -10  # Valor negativo no permitido
    }
    
    with pytest.raises(PreconditionFailed):
        CreateOffer(**offer_data).execute()


# Prueba de duplicación de postId (simulando IntegrityError)
def test_create_offer_duplicate_postId(mocker):
    # Mock de la sesión de la base de datos que simula un IntegrityError en commit
    mock_session = mocker.patch("src.commands.create_offer.Session", autospec=True)
    mock_session.return_value.commit.side_effect = IntegrityError("Duplicate entry", "Some SQL query", None)
    
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "SMALL",
        "fragile": False,
        "offer": 432
    }
    
    with pytest.raises(PreconditionFailed):
        CreateOffer(**offer_data).execute()

def test_create_offer_invalid_description_type(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": 12345,  # No es string
        "size": "SMALL",
        "fragile": False,
        "offer": 432
    }
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

# Prueba: size no es string
def test_create_offer_invalid_size_type(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": 123,  # No es string
        "fragile": False,
        "offer": 432
    }
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

# Prueba: fragile no es booleano
def test_create_offer_invalid_fragile_type(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "SMALL",
        "fragile": "False",  # No es booleano (es string)
        "offer": 432
    }
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

# Prueba: offer no es entero
def test_create_offer_invalid_offer_type(mocker):
    offer_data = {
        "userId": "a899154e-61ea-4842-8836-ec79466f82b2",
        "postId": "d9c43016-e093-4f2b-8f56-10016ee39335",
        "description": "nam repellendus aliquid",
        "size": "SMALL",
        "fragile": False,
        "offer": "432"  # No es entero (es string)
    }
    with pytest.raises(BadRequest):
        CreateOffer(**offer_data).execute()

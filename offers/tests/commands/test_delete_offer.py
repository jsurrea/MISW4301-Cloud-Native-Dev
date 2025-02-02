import pytest
import uuid
from src.commands.delete_offer import DeleteOffer
from src.errors import BadRequest, NotFound
from src.models import Offer
from unittest.mock import MagicMock

# Prueba: Eliminación exitosa de una oferta
def test_delete_offer_success(mocker):
    # Creamos un offer_id válido
    valid_offer_id = str(uuid.uuid4())
    
    # Instanciamos dummy_offer con valores dummy para cumplir la firma del __init__
    dummy_offer = Offer(
        postId="dummy_post",
        userId="dummy_user",
        description="dummy description",
        size="SMALL",  # Asumimos que el campo espera un string que es un valor válido
        fragile=False,
        offer=432
    )
    dummy_offer.id = valid_offer_id

    # Simulamos (mock) la sesión para que la consulta retorne el dummy_offer
    mock_session = mocker.patch("src.commands.delete_offer.Session", autospec=True)
    session_instance = mock_session.return_value
    session_instance.query.return_value.filter_by.return_value.first.return_value = dummy_offer

    # Ejecutamos el comando
    DeleteOffer(valid_offer_id).execute()

    # Verificamos que se hayan llamado los métodos de eliminación, commit y cierre
    session_instance.delete.assert_called_once_with(dummy_offer)
    session_instance.commit.assert_called_once()
    session_instance.close.assert_called_once()


# Prueba: offer_id es None -> BadRequest
def test_delete_offer_missing_offer_id(mocker):
    with pytest.raises(BadRequest):
        DeleteOffer(None).execute()


# Prueba: offer_id no es cadena -> BadRequest
def test_delete_offer_offer_id_not_string(mocker):
    with pytest.raises(BadRequest):
        DeleteOffer(123).execute()


# Prueba: offer_id no es un UUID válido -> BadRequest
def test_delete_offer_invalid_uuid(mocker):
    with pytest.raises(BadRequest):
        DeleteOffer("invalid-uuid").execute()


# Prueba: Oferta no encontrada -> NotFound
def test_delete_offer_not_found(mocker):
    valid_offer_id = str(uuid.uuid4())

    # Simulamos la sesión para que la consulta retorne None
    mock_session = mocker.patch("src.commands.delete_offer.Session", autospec=True)
    session_instance = mock_session.return_value
    session_instance.query.return_value.filter_by.return_value.first.return_value = None

    with pytest.raises(NotFound):
        DeleteOffer(valid_offer_id).execute()

    # Verificamos que se cierre la sesión
    session_instance.close.assert_called_once()

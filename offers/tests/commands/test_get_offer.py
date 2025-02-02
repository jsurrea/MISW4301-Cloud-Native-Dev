import pytest
import uuid
from datetime import datetime, timezone
from src.commands.get_offer import GetOffer
from src.errors import BadRequest, NotFound
from src.models import Offer, SizeEnum
from unittest.mock import MagicMock

# Función auxiliar para crear un objeto Offer dummy con datos válidos
def create_dummy_offer(valid_offer_id):
    # Creamos la oferta dummy pasando valores válidos
    dummy_offer = Offer(
        postId="dummy_post",
        userId="dummy_user",
        description="dummy description",
        size="SMALL",  # Inicialmente se espera un string, pero luego lo ajustamos
        fragile=False,
        offer=432
    )
    # Asignamos el id y convertimos size al enum correspondiente
    dummy_offer.id = valid_offer_id
    dummy_offer.size = SizeEnum.SMALL
    dummy_offer.createdAt = datetime.now(timezone.utc)
    return dummy_offer

# Prueba: Obtención exitosa de una oferta
def test_get_offer_success(mocker):
    # Creamos un offer_id válido
    valid_offer_id = str(uuid.uuid4())
    dummy_offer = create_dummy_offer(valid_offer_id)
    
    # Parcheamos la sesión para que la consulta retorne la dummy_offer
    mock_session = mocker.patch("src.commands.get_offer.Session", autospec=True)
    session_instance = mock_session.return_value
    session_instance.query.return_value.filter_by.return_value.first.return_value = dummy_offer

    result = GetOffer(valid_offer_id).execute()

    # Verificamos que en el diccionario resultante se incluyan los campos esperados
    assert result["id"] == valid_offer_id
    assert result["postId"] == dummy_offer.postId
    assert result["description"] == dummy_offer.description
    assert result["size"] == dummy_offer.size.value
    assert result["fragile"] == dummy_offer.fragile
    assert result["offer"] == dummy_offer.offer
    # Verificamos que createdAt es una cadena en formato ISO
    assert "T" in result["createdAt"]

    session_instance.close.assert_called_once()

# Prueba: offer_id es None --> BadRequest
def test_get_offer_missing_offer_id(mocker):
    with pytest.raises(BadRequest):
        GetOffer(None).execute()

# Prueba: offer_id no es una cadena --> BadRequest
def test_get_offer_offer_id_not_string(mocker):
    with pytest.raises(BadRequest):
        GetOffer(123).execute()

# Prueba: offer_id no es un UUID válido --> BadRequest
def test_get_offer_invalid_uuid(mocker):
    with pytest.raises(BadRequest):
        GetOffer("invalid-uuid").execute()

# Prueba: Oferta no encontrada --> NotFound
def test_get_offer_not_found(mocker):
    valid_offer_id = str(uuid.uuid4())
    # Parcheamos la sesión para que la consulta retorne None
    mock_session = mocker.patch("src.commands.get_offer.Session", autospec=True)
    session_instance = mock_session.return_value
    session_instance.query.return_value.filter_by.return_value.first.return_value = None

    with pytest.raises(NotFound):
        GetOffer(valid_offer_id).execute()

    session_instance.close.assert_called_once()

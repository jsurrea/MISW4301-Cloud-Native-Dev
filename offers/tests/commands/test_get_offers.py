import pytest
import uuid
from datetime import datetime, timezone
from src.commands.get_offers import GetOffers
from src.models import Offer, SizeEnum
from unittest.mock import MagicMock

# Función auxiliar para crear un objeto Offer dummy con datos válidos
def create_dummy_offer(offer_id, post, user, description="dummy description", size="SMALL", fragile=False, offer_val=432):
    # Se instancia la oferta pasando valores dummy; se convierte el size a enum después
    dummy_offer = Offer(
        postId=post,
        userId=user,
        description=description,
        size=size,  # inicialmente se pasa un string; se reasigna con el enum a continuación
        fragile=fragile,
        offer=offer_val
    )
    dummy_offer.id = offer_id
    dummy_offer.size = SizeEnum.SMALL
    dummy_offer.createdAt = datetime.now(timezone.utc)
    return dummy_offer

# Prueba: Sin filtros (retorna todas las ofertas)
def test_get_offers_no_filter(mocker):
    # Creamos dos ofertas dummy
    offer1 = create_dummy_offer(str(uuid.uuid4()), "post1", "user1")
    offer2 = create_dummy_offer(str(uuid.uuid4()), "post2", "user2")
    dummy_offers = [offer1, offer2]

    # Patch de Session y simulamos que query.all() retorna dummy_offers
    mock_session = mocker.patch("src.commands.get_offers.Session", autospec=True)
    session_instance = mock_session.return_value
    query_mock = MagicMock()
    query_mock.filter.return_value = query_mock  # permite encadenar llamadas (aunque no se usen)
    query_mock.all.return_value = dummy_offers
    session_instance.query.return_value = query_mock

    result = GetOffers().execute()

    session_instance.close.assert_called_once()
    assert isinstance(result, list)
    assert len(result) == 2
    # Verificamos la existencia de campos en el primer elemento
    offer_result = result[0]
    assert "id" in offer_result
    assert "postId" in offer_result
    assert "description" in offer_result
    assert "size" in offer_result
    assert "fragile" in offer_result
    assert "offer" in offer_result
    assert "createdAt" in offer_result
    assert "userId" in offer_result

# Prueba: Filtrar por post
def test_get_offers_filter_post(mocker):
    # Solo se creará una oferta dummy con post "post1"
    offer1 = create_dummy_offer(str(uuid.uuid4()), "post1", "user1")
    dummy_offers = [offer1]

    mock_session = mocker.patch("src.commands.get_offers.Session", autospec=True)
    session_instance = mock_session.return_value
    query_mock = MagicMock()
    query_mock.filter.return_value = query_mock
    query_mock.all.return_value = dummy_offers
    session_instance.query.return_value = query_mock

    result = GetOffers(post="post1").execute()
    session_instance.close.assert_called_once()
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["postId"] == "post1"

# Prueba: Filtrar por owner
def test_get_offers_filter_owner(mocker):
    # Solo se creará una oferta dummy con user "user2"
    offer1 = create_dummy_offer(str(uuid.uuid4()), "post1", "user2")
    dummy_offers = [offer1]

    mock_session = mocker.patch("src.commands.get_offers.Session", autospec=True)
    session_instance = mock_session.return_value
    query_mock = MagicMock()
    query_mock.filter.return_value = query_mock
    query_mock.all.return_value = dummy_offers
    session_instance.query.return_value = query_mock

    result = GetOffers(owner="user2").execute()
    session_instance.close.assert_called_once()
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["userId"] == "user2"

# Prueba: Filtrar por ambos (post y owner)
def test_get_offers_filter_both(mocker):
    # Se crean dos ofertas dummy y solo una cumple ambas condiciones
    offer1 = create_dummy_offer(str(uuid.uuid4()), "post1", "user1")
    offer2 = create_dummy_offer(str(uuid.uuid4()), "post1", "user2")
    dummy_offers = [offer1]  # solo offer1 cumple: post1 y user1

    mock_session = mocker.patch("src.commands.get_offers.Session", autospec=True)
    session_instance = mock_session.return_value
    query_mock = MagicMock()
    query_mock.filter.return_value = query_mock
    query_mock.all.return_value = dummy_offers
    session_instance.query.return_value = query_mock

    result = GetOffers(post="post1", owner="user1").execute()
    session_instance.close.assert_called_once()
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["postId"] == "post1"
    assert result[0]["userId"] == "user1"

# Prueba: Sin resultados (consulta retorna lista vacía)
def test_get_offers_no_results(mocker):
    mock_session = mocker.patch("src.commands.get_offers.Session", autospec=True)
    session_instance = mock_session.return_value
    query_mock = MagicMock()
    query_mock.filter.return_value = query_mock
    query_mock.all.return_value = []
    session_instance.query.return_value = query_mock

    result = GetOffers().execute()
    session_instance.close.assert_called_once()
    assert isinstance(result, list)
    assert len(result) == 0

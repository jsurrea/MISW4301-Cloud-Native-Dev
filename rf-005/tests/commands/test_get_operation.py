from datetime import datetime
import uuid

from pytz import timezone
from src.commands.get_operation import GetOperation
from src.errors import Unauthorized, NotFound

def assert_error(operation, error, description):
    try:
        operation.execute()
    except(error) as e:
        assert e.description == description
        assert 1 == 1, f'Exception raised'

class TestGetOperation():

    def test_get_operation_users(self, mocker):

        user_id = str(uuid.uuid4())
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 200

        mock.get.return_value.json.return_value = {"id": user_id}

        bearer = "Bearer "

        answer = GetOperation(type_op = "check_user", bearer = bearer).execute()

        assert answer["id"] == user_id

    def test_get_operation_users_fail(self, mocker):

        user_id = str(uuid.uuid4())
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 400

        bearer = "Bearer "

        assert_error(GetOperation(type_op = "check_user", bearer = bearer), Unauthorized, "Unauthorized")

    def test_get_operation_post(self, mocker):

        user_id = str(uuid.uuid4())
        route_id = str(uuid.uuid4())
        post_id = str(uuid.uuid4())
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 200


        utc = timezone('UTC')
        expireAt = datetime.now(utc)
        createdAt = datetime.now(utc)
        mock.get.return_value.json.return_value = {
            "id": post_id,
            "routeId": route_id,
            "expireAt": expireAt,
            "createdAt": createdAt,
            "userId": user_id
        }

        bearer = "Bearer "

        answer = GetOperation(type_op = "get_post", post_id = post_id, user_id = user_id, bearer = bearer).execute()

        assert answer["id"] == post_id
        assert answer["routeId"] == route_id
        assert answer["expireAt"] == expireAt
        assert answer["createdAt"] == createdAt
        assert answer["userId"] == user_id

    def test_get_operation_post_fail(self, mocker):

        user_id = str(uuid.uuid4())
        post_id = str(uuid.uuid4())
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 400

        bearer = "Bearer "

        assert_error(GetOperation(type_op = "get_post", post_id = post_id, user_id = user_id, bearer = bearer), NotFound, "Error consiguiendo el post")
    
    def test_get_operation_offers(self, mocker):

        post_id = str(uuid.uuid4())
        offer_id = str(uuid.uuid4())
        offer_id_2 = str(uuid.uuid4())
        user_id = str(uuid.uuid4())
        utc = timezone('UTC')
        createdAt = datetime.now(utc)
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 200

        mock.get.return_value.json.return_value = [
            {
                "postId": post_id,
                "description": "paquete 1",
                "id": offer_id,
                "offer": 100,
                "size": "MEDIUM",
                "fragile": True,
                "createdAt": createdAt,
                "user_id": user_id
            },
            {
                "postId": post_id,
                "description": "paquete 2",
                "id": offer_id_2,
                "offer": 50,
                "size": "MEDIUM",
                "fragile": False,
                "createdAt": createdAt,
                "user_id": user_id
            }
        ]

        bearer = "Bearer "

        answer = GetOperation(type_op = "get_offers", post_id = post_id, bearer = bearer).execute()

        assert answer[0]["postId"] == post_id
        assert answer[0]["description"] == "paquete 1"
        assert answer[0]["id"] == offer_id
        assert answer[0]["offer"] == 100
        assert answer[0]["size"] == "MEDIUM"
        assert answer[0]["fragile"] == True
        assert answer[0]["createdAt"] == createdAt
        assert answer[0]["user_id"] == user_id

        assert answer[1]["postId"] == post_id
        assert answer[1]["description"] == "paquete 2"
        assert answer[1]["id"] == offer_id_2
        assert answer[1]["offer"] == 50
        assert answer[1]["size"] == "MEDIUM"
        assert answer[1]["fragile"] == False
        assert answer[1]["createdAt"] == createdAt
        assert answer[1]["user_id"] == user_id
        
    def test_get_operation_offers_fail(self, mocker):

        post_id = str(uuid.uuid4())
        
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 400

        bearer = "Bearer "

        assert_error(GetOperation(type_op = "get_offers", post_id = post_id, bearer = bearer), NotFound, "Error consiguiendo las ofertas")

    def test_get_operation_route(self, mocker):

        route_id = str(uuid.uuid4())
        flight_id = str(uuid.uuid4())
        utc = timezone('UTC')
        createdAt = datetime.now(utc)

        plannedStartDate = datetime.now(utc)
        plannedEndDate = datetime.now(utc)
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 200

        mock.get.return_value.json.return_value = {
            "id": route_id,
            "bagCost": 1000,
            "plannedStartDate": plannedStartDate,
            "plannedEndDate": plannedEndDate,
            "flightId": flight_id,
            "sourceAirportCode": "BOG",
            "sourceCountry": "Colombia",
            "destinyAirportCode": "YKZ",
            "destinyCountry": "Canada",
            "createdAt": createdAt
        }

        bearer = "Bearer "

        answer = GetOperation(type_op = "get_route", route_id = route_id, bearer = bearer).execute()

        assert answer["id"] == route_id
        assert answer["bagCost"] == 1000
        assert answer["plannedStartDate"] == plannedStartDate
        assert answer["plannedEndDate"] == plannedEndDate
        assert answer["flightId"] == flight_id
        assert answer["sourceAirportCode"] == "BOG"
        assert answer["sourceCountry"] == "Colombia"
        assert answer["destinyAirportCode"] == "YKZ"
        assert answer["destinyCountry"] == "Canada"
        assert answer["createdAt"] == createdAt

    def test_get_operation_route_fail(self, mocker):

        route_id = str(uuid.uuid4())
        
        mock = mocker.patch("src.commands.get_operation.requests")

        mock.get.return_value.status_code = 400

        bearer = "Bearer "

        assert_error(GetOperation(type_op = "get_route", route_id = route_id, bearer = bearer), NotFound, "Error consiguiendo el trayecto")

    def test_get_operation_scores(self, mocker):

        user_id = str(uuid.uuid4())
        post_id = str(uuid.uuid4())
        offer_id = str(uuid.uuid4())
        offer_id_2 = str(uuid.uuid4())
        utc = timezone('UTC')
        createdAt = datetime.now(utc)

        offers = [
            {
                "postId": post_id,
                "description": "paquete 1",
                "id": offer_id,
                "offer": 100,
                "size": "MEDIUM",
                "fragile": True,
                "createdAt": createdAt,
                "user_id": user_id
            },
            {
                "postId": post_id,
                "description": "paquete 2",
                "id": offer_id_2,
                "offer": 50,
                "size": "MEDIUM",
                "fragile": False,
                "createdAt": createdAt,
                "user_id": user_id
            }
        ]

        bagCost = 1000

        mock = mocker.patch("src.commands.get_operation.requests")

        mock.post.return_value.status_code = 200

        mock.post.return_value.json.return_value = [
            {"offer_id": offer_id, "score": 100 - (0.5*1000)},
            {"offer_id": offer_id_2, "score": 50 - (0.5*1000)}]

        answer = GetOperation(type_op = "get_scores", offers = offers, bagCost = bagCost).execute()

        assert answer[0]["score"] == 100 - (0.5*1000)
        assert answer[0]["offer_id"] == offer_id
        assert answer[1]["score"] == 50 - (0.5*1000)
        assert answer[1]["offer_id"] == offer_id_2

    def test_get_operation_scores_fail(self, mocker):

        user_id = str(uuid.uuid4())
        post_id = str(uuid.uuid4())
        offer_id = str(uuid.uuid4())
        offer_id_2 = str(uuid.uuid4())
        utc = timezone('UTC')
        createdAt = datetime.now(utc)

        offers = [
            {
                "postId": post_id,
                "description": "paquete 1",
                "id": offer_id,
                "offer": 100,
                "size": "MEDIUM",
                "fragile": True,
                "createdAt": createdAt,
                "user_id": user_id
            },
            {
                "postId": post_id,
                "description": "paquete 2",
                "id": offer_id_2,
                "offer": 50,
                "size": "MEDIUM",
                "fragile": False,
                "createdAt": createdAt,
                "user_id": user_id
            }
        ]

        bagCost = 1000

        mock = mocker.patch("src.commands.get_operation.requests")

        mock.post.return_value.status_code = 400

        assert_error(GetOperation(type_op = "get_scores", offers = offers, bagCost = bagCost), NotFound, "Error consiguiendo los scores")



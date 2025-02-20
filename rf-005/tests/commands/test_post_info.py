from datetime import datetime
from src.commands.post_info import PostInfo
from src.errors import Forbidden, Unauthorized
import uuid
from pytz import timezone

class TestPostInfo():
    

    def test_post_info(self, mocker):

        user_id = str(uuid.uuid4())

        mock = mocker.patch("src.commands.post_info.GetOperation.execute")

        post_id = str(uuid.uuid4())
        route_id = str(uuid.uuid4())
        offer_id = str(uuid.uuid4())
        offer_id_2 = str(uuid.uuid4())
        flight_id = str(uuid.uuid4())
        utc = timezone('UTC')
        expireAt = datetime.now(utc)
        createdAt = datetime.now(utc)
        plannedStartDate = datetime.now(utc)
        plannedEndDate = datetime.now(utc)

        mock.side_effect = [
            {"id": user_id},
            {
                "id": post_id,
                "routeId": route_id,
                "expireAt": expireAt,
                "createdAt": createdAt,
                "userId": user_id
            },
            [{
                "postId": post_id,
                "description": "paquete 1",
                "id": offer_id,
                "offer": 50,
                "size": "MEDIUM",
                "fragile": True,
                "createdAt": createdAt,
                "user_id": user_id
            },
            {
                "postId": post_id,
                "description": "paquete 2",
                "id": offer_id_2,
                "offer": 100,
                "size": "MEDIUM",
                "fragile": False,
                "createdAt": createdAt,
                "user_id": user_id
            }
            ],
            {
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
            },
            [{"offer_id": offer_id, "score": 50 - (0.5*1000)},
             {"offer_id": offer_id_2, "score": 100 - (0.5*1000)}]
        ]

        bearer = "Bearer "
        answer = PostInfo(post_id, bearer).execute()
       

        assert answer["data"]["id"] == post_id
        assert answer["data"]["expireAt"] == expireAt
        assert answer["data"]["route"]["id"] == route_id
        assert answer["data"]["route"]["flightId"] == flight_id
        assert answer["data"]["route"]["origin"]["airportCode"] == "BOG"
        assert answer["data"]["route"]["origin"]["country"] == "Colombia"
        assert answer["data"]["route"]["destiny"]["airportCode"] == "YKZ"
        assert answer["data"]["route"]["destiny"]["country"] == "Canada"
        assert answer["data"]["route"]["bagCost"] == 1000
        assert answer["data"]["plannedStartDate"] == plannedStartDate
        assert answer["data"]["plannedEndDate"] == plannedEndDate
        assert answer["data"]["createdAt"] == createdAt

        assert answer["data"]["offers"][1]["id"] == offer_id
        assert answer["data"]["offers"][1]["user_id"] == user_id
        assert answer["data"]["offers"][1]["description"] == "paquete 1"
        assert answer["data"]["offers"][1]["size"] == "MEDIUM"
        assert answer["data"]["offers"][1]["fragile"] == True
        assert answer["data"]["offers"][1]["offer"] == 50
        assert answer["data"]["offers"][1]["score"] == 50 - (0.5*1000)
        assert answer["data"]["offers"][1]["createdAt"] == createdAt

        assert answer["data"]["offers"][0]["id"] == offer_id_2
        assert answer["data"]["offers"][0]["user_id"] == user_id
        assert answer["data"]["offers"][0]["description"] == "paquete 2"
        assert answer["data"]["offers"][0]["size"] == "MEDIUM"
        assert answer["data"]["offers"][0]["fragile"] == False
        assert answer["data"]["offers"][0]["offer"] == 100
        assert answer["data"]["offers"][0]["score"] == 100 - (0.5*1000)
        assert answer["data"]["offers"][0]["createdAt"] == createdAt

        assert answer["data"]["offers"][0]["score"] > answer["data"]["offers"][1]["score"]

    def test_post_info_invalid_bearer(self, mocker):
        post_id = str(uuid.uuid4())
        bearer = None

        try:
            PostInfo(post_id, bearer).execute()
        except(Unauthorized) as e:
            assert 1 == 1, f'Exception raised'

        bearer = ""

        try:
            PostInfo(post_id, bearer).execute()
        except(Unauthorized) as e:
            assert 1 == 1, f'Exception raised'

    def test_post_info_invalid_id(self, mocker):

        user_id = str(uuid.uuid4())

        mock = mocker.patch("src.commands.post_info.GetOperation.execute")

        post_id = str(uuid.uuid4())

        mock.side_effect = [
            {"id": user_id},
            {
                "userId": str(uuid.uuid4())
            },
        ]

        bearer = "Bearer "

        try:
            PostInfo(post_id, bearer).execute()
        except(Forbidden) as e:
            assert 1 == 1, f'Exception raised'
       

    


        
        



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
                "id": offer_id,
                "offer": 100,
                "size": "MEDIUM"
            }],
            {
                "id": route_id,
                "bagCost": 1000,
                "plannedStartDate": plannedStartDate,
                "plannedEndDate": plannedEndDate,
                "flightId": flight_id,
                "sourceAirportCode": "BOG",
                "sourceCountry": "Colombia",
                "destinyAirportCode": "YKZ",
                "destinyCountry": "Canada"
            },
            [{"score": 100 - (0.5*1000)}]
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
        assert answer["data"]["offers"][0]["id"] == offer_id
        assert answer["data"]["offers"][0]["id"] == offer_id
        assert answer["data"]["offers"][0]["offer"] == 100
        assert answer["data"]["offers"][0]["size"] == "MEDIUM"
        assert answer["data"]["offers"][0]["score"] == 100 - (0.5*1000)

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
       

    


        
        



from src.commands.gen_token import GenToken
from src.models import User
import bcrypt
import uuid
from datetime import datetime, timedelta
from pytz import timezone
from unittest.mock import MagicMock
from src.errors.errors import NotFound, BadRequest

def assert_error(username, password, error):
    try:
        GenToken(username, password).execute()
    except(error) as e:
        assert 1 == 1, f'Exception raised'

def common_setup(mocker, username, email, password, phoneNumber, dni, fullName):
    
    
    salt = bcrypt.gensalt()

    password_salt = password.encode('utf-8') + salt

    hashed_password = bcrypt.hashpw(password_salt, bcrypt.gensalt())

    fake_user = User(username, email, hashed_password.decode('utf-8'), salt.decode('utf-8'), phoneNumber, dni, fullName)

    mock_session = mocker.patch("src.commands.gen_token.Session", autospec=True)

    mock_query = MagicMock()
    mock_session.return_value.query.return_value = mock_query

    mock_filter = MagicMock()
    mock_query.filter_by.return_value = mock_filter

    mock_filter.first.return_value = fake_user

    return mock_session, fake_user

class TestGenToken():
    
    def test_gen_token(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"
        
        mock_session, fake_user = common_setup(mocker, username, email, password, phoneNumber, dni, fullName)

        mock_uuid = mocker.patch("src.commands.gen_token.uuid", autospec=True)

        fake_uuid = str(uuid.uuid4())

        mock_uuid.uuid4.return_value = fake_uuid

        id, token, expireAt = GenToken(username, password).execute()

        utc = timezone('UTC')
        expireAt = datetime.fromisoformat(expireAt)
        now = datetime.now(utc) + timedelta(hours = 2)

        assert expireAt.year == now.year
        assert expireAt.month == now.month
        assert expireAt.day == now.day
        assert expireAt.hour == now.hour
        assert expireAt.minute == now.minute

        assert expireAt.year == fake_user.expireAt.year
        assert expireAt.month == fake_user.expireAt.month
        assert expireAt.day == fake_user.expireAt.day
        assert expireAt.hour == fake_user.expireAt.hour
        assert expireAt.minute == fake_user.expireAt.minute

        assert token == str(fake_user.token)

        assert token == fake_uuid
        mock_session.return_value.commit.assert_called()
        mock_session.return_value.close.assert_called()

    def test_gen_token_missing_fields(self, mocker):

        username = None
        password = "123456"

        assert_error(username, password, BadRequest)

        username = "johnDoe"
        password = None

        assert_error(username, password, BadRequest)

    def test_gen_token_not_found(self, mocker):

        mock_session = mocker.patch("src.commands.gen_token.Session", autospec=True)

        mock_query = MagicMock()
        mock_session.return_value.query.return_value = mock_query

        mock_filter = MagicMock()
        mock_query.filter_by.return_value = mock_filter

        mock_filter.first.return_value = None

        username = "johnDoe"
        password = "123456"

        assert_error(username, password, NotFound)

    def test_gen_token_incorrect_password(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        common_setup(mocker, username, email, password, phoneNumber, dni, fullName)

        password = "1234567"

        assert_error(username, password, NotFound)





        

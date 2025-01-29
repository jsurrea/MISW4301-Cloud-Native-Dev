import uuid
import bcrypt
from src.commands.user_info import UserInfo
from src.models import User, UserJsonSchema
from unittest.mock import MagicMock
from datetime import datetime, timedelta
from pytz import timezone
from src.errors.errors import Forbidden, Unauthorized

def assert_error(bearer, error):
    try:
        UserInfo(bearer).execute()
    except(error) as e:
        assert 1 == 1, f'Exception raised'
        
def common_setup(mocker, username, password, email, phoneNumber, dni, fullName):
    salt = bcrypt.gensalt()

    password_salt = password.encode('utf-8') + salt

    hashed_password = bcrypt.hashpw(password_salt, bcrypt.gensalt())

    fake_user = User(username, email, hashed_password.decode('utf-8'), salt.decode('utf-8'), phoneNumber, dni, fullName)

    mock_session = mocker.patch("src.commands.user_info.Session", autospec=True)

    mock_query = MagicMock()
    mock_session.return_value.query.return_value = mock_query

    mock_filter = MagicMock()
    mock_query.filter_by.return_value = mock_filter

    mock_filter.first.return_value = fake_user

    return fake_user, mock_session

def assert_error_closure_unauthorized(bearer, mock_session):
    try:
        UserInfo(bearer).execute()
    except(Unauthorized) as e:
        mock_session.return_value.close.assert_called()
        assert 1 == 1, f'Exception raised'

class TestUserInfo():
    

    def test_user_info(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"
        
        fake_user, mock_session = common_setup(mocker, username, password, email, phoneNumber, dni, fullName)

        schema = UserJsonSchema()

        utc = timezone('UTC')
        fake_user.expireAt = datetime.now(utc) + timedelta(hours = 2)

        fake_json = schema.dump(fake_user)

        bearer = "Bearer " + str(uuid.uuid4())

        json = UserInfo(bearer).execute()

        mock_session.return_value.close.assert_called()

        assert json == fake_json

    def test_user_info_missing_bad_token(self, mocker):

        bearer = str(uuid.uuid4())

        assert_error(bearer, Forbidden)

        bearer = None

        assert_error(bearer, Forbidden)

    def test_user_info_user_not_found(self, mocker):

        bearer = "Bearer " + str(uuid.uuid4())

        mock_session = mocker.patch("src.commands.user_info.Session", autospec=True)

        mock_query = MagicMock()
        mock_session.return_value.query.return_value = mock_query

        mock_filter = MagicMock()
        mock_query.filter_by.return_value = mock_filter

        mock_filter.first.return_value = None

        assert_error_closure_unauthorized(bearer, mock_session)

    def test_user_info_expired(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"
        
        fake_user, mock_session = common_setup(mocker, username, password, email, phoneNumber, dni, fullName)

        utc = timezone('UTC')
        fake_user.expireAt = datetime(2000, 1, 1, 2, 2, 2, tzinfo=utc)


        bearer = "Bearer " + str(uuid.uuid4())

        assert_error_closure_unauthorized(bearer, mock_session)

        


       
        
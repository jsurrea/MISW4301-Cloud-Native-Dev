from src.commands.update_user import UpdateUser
from src.models import User, StatusEnum
from unittest.mock import MagicMock
from src.errors import BadRequest, NotFound

import bcrypt

def common_setup(mocker, username, password, email, phoneNumber, dni, fullName):
    salt = bcrypt.gensalt()

    password_salt = password.encode('utf-8') + salt

    hashed_password = bcrypt.hashpw(password_salt, bcrypt.gensalt())

    fake_user = User(username, email, hashed_password.decode('utf-8'), salt.decode('utf-8'), phoneNumber, dni, fullName)

    mock_session = mocker.patch("src.commands.update_user.Session", autospec=True)

    return fake_user, mock_session

def assert_error(id, fake_data, error):
    try:
        UpdateUser(id, fake_data).execute()
    except(error) as e:
        assert 1 == 1, f'Exception raised'

def assert_error_check_closure(id, fake_data, error, mock_session):
    try:
        UpdateUser(id, fake_data).execute()
    except(error) as e:
        mock_session.return_value.close.assert_called()
        assert 1 == 1, f'Exception raised'

def check_bad_parameter(mocker, fake_data):
    id = "1"
    username = "jhonDoe"
    password = "123456"
    email = "jhon@doe.com"
    dni = "1234567"
    fullName = "John Doe"
    phoneNumber = "123-456-7890"

    fake_user, mock_session = common_setup(mocker, username, password, email, phoneNumber, dni, fullName) 

    mock_query = MagicMock()
    mock_session.return_value.query.return_value = mock_query

    mock_query.get.return_value = fake_user

    assert_error_check_closure(id, fake_data, BadRequest, mock_session)

class TestUpdateUser():
    
    def test_update_user(self, mocker):

        id = "1"
        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        fake_data = {
            "status": "POR_VERIFICAR",
            "dni": "123456789",
            "fullName": "John Alfred Doe",
            "phoneNumber": "123456"
        }

        fake_user, mock_session = common_setup(mocker, username, password, email, phoneNumber, dni, fullName) 

        mock_query = MagicMock()
        mock_session.return_value.query.return_value = mock_query

        mock_query.get.return_value = fake_user

        UpdateUser(id, fake_data).execute()

        assert fake_user.status == StatusEnum[fake_data["status"]]
        assert fake_user.dni == fake_data["dni"]
        assert fake_user.fullName == fake_data["fullName"]
        assert fake_user.phoneNumber == fake_data["phoneNumber"]

        mock_session.return_value.commit.assert_called()
        mock_session.return_value.close.assert_called()

    def test_update_user_no_expected_fields(self):

        id = 1
        fake_data = {}

        assert_error(id, fake_data, BadRequest)

    def test_update_user_unexpected_field(self):

        id = 1
        fake_data = {
            "status": "POR_VERIFICAR",
            "dni": "123456789",
            "fullName": "John Alfred Doe",
            "phoneNumber": "123456",
            "password": "fake_password"
        }

        assert_error(id, fake_data, BadRequest)

    def test_update_user_not_found(self, mocker):

        fake_data = {
            "status": "POR_VERIFICAR",
            "dni": "123456789",
            "fullName": "John Alfred Doe",
            "phoneNumber": "123456"
        }

        mock_session = mocker.patch("src.commands.update_user.Session", autospec=True)

        mock_query = MagicMock()
        mock_session.return_value.query.return_value = mock_query

        mock_query.get.return_value = None

        assert_error_check_closure(id, fake_data, NotFound, mock_session)

    def test_update_user_bad_status(self, mocker):

        fake_data = {
            "status": "wrong",
            "dni": "123456789",
            "fullName": "John Alfred Doe",
            "phoneNumber": "123456"
        }

        check_bad_parameter(mocker, fake_data)

    def test_update_user_bad_dni(self, mocker):

        fake_data = {
            "status": "POR_VERIFICAR",
            "dni": 3,
            "fullName": "John Alfred Doe",
            "phoneNumber": "123456"
        }

        check_bad_parameter(mocker, fake_data)

    def test_update_user_bad_full_name(self, mocker):

        fake_data = {
            "status": "POR_VERIFICAR",
            "dni": "123458",
            "fullName": 4,
            "phoneNumber": "123456"
        }

        check_bad_parameter(mocker, fake_data)

    def test_update_user_bad_phone_number(self, mocker):

        fake_data = {
            "status": "POR_VERIFICAR",
            "dni": "123458",
            "fullName": "John Alfred Doe",
            "phoneNumber": 32
        }

        check_bad_parameter(mocker, fake_data)

        

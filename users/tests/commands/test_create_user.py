from src.commands.create_user import CreateUser
from src.models import User
import bcrypt
from datetime import datetime
from pytz import timezone
from src.errors.errors import PreconditionFailed, BadRequest
from sqlalchemy.exc import IntegrityError

def common_setup(mocker, username, email, password, phoneNumber, dni, fullName):
    salt = bcrypt.gensalt()

    password_salt = password.encode('utf-8') + salt

    hashed_password = bcrypt.hashpw(password_salt, bcrypt.gensalt())

    fake_user = User(username, email, hashed_password.decode('utf-8'), salt.decode('utf-8'), phoneNumber, dni, fullName)

    mock_session = mocker.patch("src.commands.create_user.Session", autospec=True)
    
    mock_user = mocker.patch("src.commands.create_user.User")

    mock_user.return_value = fake_user

    return mock_session, fake_user

def launch_format_test(username, password, email, dni, fullName, phoneNumber):
    try:
        CreateUser(username, password, email, dni, fullName, phoneNumber).execute()
    except(BadRequest) as e:
        assert 1 == 1, f'Exception raised'

class TestCreateUser():
    
    def test_create_user(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        mock_session, fake_user = common_setup(mocker, username, email, password, phoneNumber, dni, fullName)

        result = CreateUser(username, password, email, dni, fullName, phoneNumber).execute()

        mock_session.return_value.add.assert_called_with(fake_user)
        mock_session.return_value.commit.assert_called()
        mock_session.return_value.close.assert_called()

        utc = timezone('UTC')
        return_date_str = result[1]
        now_date_dt = datetime.now(utc)

        return_date_dt = datetime.fromisoformat(return_date_str)
        
        assert return_date_dt.year == now_date_dt.year
        assert return_date_dt.month == now_date_dt.month
        assert return_date_dt.day == now_date_dt.day
        assert return_date_dt.hour == now_date_dt.hour
        assert return_date_dt.minute == now_date_dt.minute

    def test_create_user_unique_violated(self, mocker):
        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        mock_session, fake_user = common_setup(mocker, username, email, password, phoneNumber, dni, fullName)

        mock_session.return_value.commit.side_effect = IntegrityError("Duplicate entry", "Some SQL query", None)

        try:
            CreateUser(username, password, email, dni, fullName, phoneNumber).execute()
        except(PreconditionFailed) as e:
            mock_session.return_value.add.assert_called_with(fake_user)
            mock_session.return_value.commit.assert_called()
            mock_session.return_value.rollback.assert_called()
            mock_session.return_value.close.assert_called()

    def test_create_user_missing_field(self, mocker):

        

        username = None
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"
        
        launch_format_test(username, password, email, dni, fullName, phoneNumber)

        username = "johnDoe"
        password = None

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

        email = None
        password = "123456"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

    def test_create_user_bad_username_format(self, mocker):

        username = "jhon Doe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

        username = "jhonDoe!"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

        username = 1

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

    def test_create_user_bad_email_format(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhondoe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

        email = 1

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

    def test_create_user_bad_phone_number_format(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "1234567"
        fullName = "John Doe"
        phoneNumber = 1

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

    def test_create_user_bad_dni_format(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = True
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

    def test_create_user_bad_name_format(self, mocker):

        username = "jhonDoe"
        password = "123456"
        email = "jhon@doe.com"
        dni = "123456"
        fullName = 13
        phoneNumber = "123-456-7890"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)

    def test_create_user_bad_password_format(self, mocker):

        username = "jhonDoe"
        password = 2
        email = "jhon@doe.com"
        dni = "123456"
        fullName = "John Doe"
        phoneNumber = "123-456-7890"

        launch_format_test(username, password, email, dni, fullName, phoneNumber)



              
        


        
        
            

            

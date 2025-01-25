from flask import Flask
from dotenv import load_dotenv, find_dotenv
import os

os.environ['ENV'] = 'development'
env_file = find_dotenv('./.env.development')
load_dotenv(env_file)

app = Flask(__name__)


"""
from .models import User, UserJsonSchema
from .session import Session
session = Session()
session.query(User).delete()
session.commit()
user = User("dani22002", "d.escalante@uniandes.edu.co", "123456", "123456")

session.add(user)
session.commit()

user_schema = UserJsonSchema()

user = session.query(User).all()[0]

print(user_schema.dump(user))
"""






import os
import requests

from .errors import Forbidden, Unauthorized


def get_user_info_from_token(auth_header):
    users_path = os.environ["USERS_PATH"]

    if not auth_header:
        raise Forbidden()

    headers = {"Authorization": auth_header}
    response = requests.get(f"{users_path}/users/me", headers=headers)

    if response.status_code != 200:
        raise Unauthorized()

    return response.json()


def validate_header_for_secret_token(auth_header):
    auth_header = auth_header.strip().replace("Bearer ", "")
    secret_token = os.environ["SECRET_TOKEN"]

    if not auth_header:
        raise Forbidden()

    if auth_header != secret_token:
        raise Unauthorized()

    return True

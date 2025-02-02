import os
import requests

from .errors import Forbidden, Unauthorized


def get_user_id_from_token(auth_header):
    users_path = os.environ["USERS_PATH"]

    if not auth_header:
        raise Forbidden()

    headers = {"Authorization": auth_header}
    response = requests.get(f"{users_path}/users/me", headers=headers)

    if response.status_code != 200:
        raise Unauthorized()

    return response.json().get("id")

class ApiError(Exception):
    code = 422
    description = "Mensaje por defecto"

    def __init__(self, description=None):
        if description:
            self.description = description


class BadRequest(ApiError):
    code = 400
    description = "Bad Request"

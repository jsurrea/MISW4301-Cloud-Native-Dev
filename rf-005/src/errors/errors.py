class ApiError(Exception):
    code = 422
    description = "Mensaje por defecto"

class Unauthorized(ApiError):
    code = 401
    description = "Unauthorized"

class NotFound(ApiError):
    code = 404
    description = "NotFound"

class Forbidden(ApiError):
    code = 403
    description = "Forbidden"
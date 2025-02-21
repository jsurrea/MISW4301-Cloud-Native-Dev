class ApiError(Exception):
    code = 422
    description = "Mensaje por defecto"

class BadRequest(ApiError):
    code = 400
    description = "Bad Request"

class Unauthorized(ApiError):
    code = 401
    description = "Unauthorized"

class Forbidden(ApiError):
    code = 403
    description = "Forbidden"

class NotFound(ApiError):
    code = 404
    description = "NotFound"

class PreconditionFailed(ApiError):
    code = 412
    description = "Precondition Failed"
    
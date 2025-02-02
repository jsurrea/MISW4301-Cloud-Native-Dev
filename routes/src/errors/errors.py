class ApiError(Exception):
    code = 422
    description = "Mensaje por defecto"

class BadRequest(ApiError):
    code = 400
    description = "Bad Request"

class PreconditionFailed(ApiError):
    code = 412
    description = "Precondition Failed"

class NotFound(ApiError):
    code = 404
    description = "Not Found"

class Forbidden(ApiError):
    code = 403
    description = "Forbidden"

class Unauthorized(ApiError):
    code = 401
    description = "Unauthorized"
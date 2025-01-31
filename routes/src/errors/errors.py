class ApiError(Exception):
    code = 422
    description = "Default message"

class BadRequest(ApiError):
    code = 400
    description = "Bad request"

class Unauthorized(ApiError):
    code = 401
    description = "Unauthorized"

class Forbidden(ApiError):
    code = 403
    description = "Forbidden"

class NotFound(ApiError):
    code = 404
    description = "Not found"

class PreconditionFailed(ApiError):
    code = 412
    description = "Precondition failed"


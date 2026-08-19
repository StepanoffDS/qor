from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class ConflictError(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "conflict"
    default_detail = "The requested operation conflicts with existing data."

    def __init__(self, detail=None, code=None, fields=None):
        self.detail = {
            "detail": detail or self.default_detail,
            "code": code or self.default_code,
        }
        if fields:
            self.detail["fields"] = fields


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(response.data, dict) and {"detail", "code"}.issubset(response.data):
        return response

    if response.status_code == status.HTTP_400_BAD_REQUEST:
        response.data = {
            "detail": "Validation error.",
            "code": "validation_error",
            "fields": response.data,
        }
    elif response.status_code == status.HTTP_404_NOT_FOUND:
        response.data = {
            "detail": "Resource not found.",
            "code": "not_found",
        }
    else:
        response.data = {
            "detail": str(response.data.get("detail", "Request failed"))
            if isinstance(response.data, dict)
            else str(response.data),
            "code": getattr(exc, "default_code", "error"),
        }
    return response

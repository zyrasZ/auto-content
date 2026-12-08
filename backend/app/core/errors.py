"""Unified domain error types and JSON error envelope handlers."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class CreatorAPIError(Exception):
    """Domain error serialized to { error: { code, message, fieldErrors } }."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        field_errors: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.field_errors = field_errors or {}


def error_response(
    status_code: int,
    code: str,
    message: str,
    field_errors: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "fieldErrors": field_errors or {},
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(CreatorAPIError)
    async def handle_creator_error(_: Request, exc: CreatorAPIError) -> JSONResponse:
        return error_response(exc.status_code, exc.code, exc.message, exc.field_errors)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        field_errors: dict[str, str] = {}
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", []) if part not in ("body", "query", "path")]
            key = ".".join(loc) if loc else "request"
            if key not in field_errors:
                field_errors[key] = str(err.get("msg", "Giá trị không hợp lệ."))
        first_msg = next(iter(field_errors.values()), "Dữ liệu gửi lên không hợp lệ.")
        return error_response(422, "VALIDATION_ERROR", first_msg, field_errors)

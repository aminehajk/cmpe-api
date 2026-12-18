import traceback
from collections import defaultdict

from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def catch_exception(request: Request, call_next):
    """
    Catch and handle exception from a method and parse it to user friendly data
    :param request: the http request handled
    :param call_next: the function that will be called
    :return: a JSON response return to the user
    """
    try:
        return call_next(request)
    except Exception as exc:
        traceback.print_exc()
        return JSONResponse(
            status_code=500, content=jsonable_encoder({"name": exc.__class__.__name__, "detail": exc.args})
        )


def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handle RequestValidationError and format the issue to user friendly data
    :param _: the http request handled
    :param exc: error raised
    :return: a JSON response return to the user
    """
    reformatted_message = defaultdict(list)
    for error in exc.errors():
        loc = error["loc"]
        msg = error["msg"]

        filtered_loc = loc[1:] if loc[0] in {"body", "query", "path"} else loc
        field_string = ".".join(str(loc_part) for loc_part in filtered_loc)  # nested fields with dot-notation

        reformatted_message[field_string].append(msg)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=jsonable_encoder({"detail": "Invalid request", "errors": reformatted_message}),
    )

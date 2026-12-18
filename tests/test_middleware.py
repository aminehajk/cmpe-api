import json

from fastapi import HTTPException, status
from fastapi.exceptions import RequestValidationError
from pytest import fixture, mark

from ei.cmpe.cmpe_api.middleware import catch_exception, handle_validation_error


@fixture
def call_next_failure(request, mocker, faker):
    exception, params = request.param

    def raise_exception():
        raise exception(**params)

    func = mocker.Mock(side_effect=lambda x: raise_exception())
    yield func


@mark.parametrize(
    "call_next_failure",
    [(Exception, {}), (ValueError, {}), (HTTPException, {"status_code": status.HTTP_403_FORBIDDEN})],
    indirect=True,
)
def test_catch_exceptions(mock_request, call_next_failure):
    json_response = catch_exception(mock_request, call_next_failure)
    data = json.loads(json_response.body)

    assert "name" in data
    assert "detail" in data


@fixture
def mock_request_validation_error(mocker) -> RequestValidationError:
    cls = mocker.patch("fastapi.exceptions.RequestValidationError", create=True)
    request_validation_error = cls()
    request_validation_error.errors.return_value = [
        {"loc": ["body", "size"], "msg": "value is not a valid integer", "type": "type_error.integer"}
    ]
    yield request_validation_error


def test_handle_validation_error(mock_request, mock_request_validation_error):
    json_response = handle_validation_error(mock_request, mock_request_validation_error)

    data = json.loads(json_response.body)

    assert data["detail"] == "Invalid request"
    assert "errors" in data

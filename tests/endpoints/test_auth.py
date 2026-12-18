from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import User


def test_authenticate(mock_astro_handler_get_user_admin, mock_validate_jwt, headers, client):
    response = client.get("/authenticate", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    try:
        User(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_authenticate_user(mock_astro_handler_get_user_allowed, mock_validate_jwt, headers, client):
    user = mock_astro_handler_get_user_allowed.return_value

    # mock_validate_jwt retourne un RHBKUser avec username="TESTUSER".
    # mock_astro_handler_get_user_allowed intercepte l'appel Astro pour retourner un user avec équipe autorisée.
    mock_validate_jwt.return_value.username = user.persoid

    response = client.get("/authenticate", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    try:
        user_obj = User(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

    assert user_obj.persoid == user.persoid, "Returned user persoid does not match expected"


def test_authenticate_forbidden(mock_astro_handler_get_user_not_allowed, mock_validate_jwt, headers, client):
    response = client.get("/authenticate", headers=headers)
    assert response.status_code == status.HTTP_403_FORBIDDEN

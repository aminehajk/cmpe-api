from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import AllowedTeamRead


def test_create_allowed_team(mock_astro_handler_get_user, mock_validate_jwt, headers, client, make_team_code):
    code = make_team_code()
    response = client.post("/admin/allowed_teams", headers=headers, json={"code": code})

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    try:
        AllowedTeamRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

    assert "code" in data
    assert "added_at" in data
    assert "updated_at" in data
    assert data["code"] == code
    assert data["added_at"] is not None
    assert data["updated_at"] is not None


def test_fetch_allowed_teams(mock_astro_handler_get_user, mock_validate_jwt, allowed_team_in_db, headers, client):
    response = client.get("/admin/allowed_teams", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    try:
        for d in data:
            AllowedTeamRead(**d)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_delete_allowed_team(mock_astro_handler_get_user, mock_validate_jwt, allowed_team_in_db, headers, client):
    response = client.delete(f"/admin/allowed_teams/{allowed_team_in_db.code}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_allowed_team(mock_astro_handler_get_user, mock_validate_jwt, allowed_team_in_db, headers, client):
    response = client.get(f"/admin/allowed_teams/{allowed_team_in_db.code}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    try:
        AllowedTeamRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import AstroTeamRead


def test_create_team(
    make_team_code,
    mock_astro_connector_get_user,
    mock_validate_jwt,
    faker,
    headers,
    client,
):
    name = make_team_code()
    response = client.post(
        "/admin/teams",
        headers=headers,
        json={
            "name": name,
        },
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    try:
        AstroTeamRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

    assert "name" in data
    assert data["name"] == name


def test_fetch_teams(mock_astro_connector_get_user, mock_validate_jwt, astro_team_in_db, headers, client):
    response = client.get("/admin/teams", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 1


def test_delete_team(mock_astro_connector_get_user, mock_validate_jwt, astro_team_in_db, headers, client):
    response = client.delete(f"/admin/teams/{astro_team_in_db.name}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_team(mock_astro_connector_get_user, mock_validate_jwt, astro_team_in_db, headers, client):
    response = client.get(f"/admin/teams/{astro_team_in_db.name}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    try:
        AstroTeamRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_update_team(mock_astro_connector_get_user, mock_validate_jwt, faker, astro_team_in_db, headers, client):
    new_team_code = faker.bothify("#?##").upper()

    response = client.put(f"/admin/teams/{astro_team_in_db.name}", headers=headers, json={"name": new_team_code})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        AstroTeamRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

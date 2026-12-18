from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import RobinRead


def test_create_robin_application(
    mock_astro_connector_get_user,
    mock_validate_jwt,
    faker,
    astro_team_in_db,
    headers,
    client,
):
    name = faker.bothify("####").upper()
    description = faker.sentence()

    response = client.post(
        "/admin/robins",
        headers=headers,
        json={"name": name, "description": description, "astro_team_name": astro_team_in_db.name},
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    try:
        RobinRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

    assert "name" in data
    assert data["name"] == name
    assert data["description"] == description
    assert data["astro_team_name"] == astro_team_in_db.name


def test_fetch_robin_applications(
    mock_astro_connector_get_user, mock_validate_jwt, robin_application_in_db, headers, client
):
    team = {"name": robin_application_in_db.astro_team_name}
    response = client.get("/admin/robins", params=team, headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 1


def test_delete_robin_application(
    mock_astro_connector_get_user, mock_validate_jwt, robin_application_in_db, headers, client
):
    response = client.delete(f"/admin/robins/{robin_application_in_db.name}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_robin_application(
    mock_astro_connector_get_user, mock_validate_jwt, robin_application_in_db, headers, client
):
    response = client.get(f"/admin/robins/{robin_application_in_db.name}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    try:
        RobinRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_update_robin_application(
    mock_astro_connector_get_user, mock_validate_jwt, faker, robin_application_in_db, headers, client
):
    description = faker.sentence()

    response = client.put(
        f"/admin/robins/{robin_application_in_db.name}",
        headers=headers,
        json={
            "name": robin_application_in_db.name,
            "description": description,
            "astro_team_name": robin_application_in_db.astro_team_name,
        },
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        RobinRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

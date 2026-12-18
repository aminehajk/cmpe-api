"""
Test module of /projecttypes endpoints
"""

from fastapi import status

from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum


def test_fetch_projecttypes(mock_astro_handler_get_user, mock_validate_jwt, headers, client):
    response = client.get("/projecttypes", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert len(data) == len(list(ProjectTypeEnum))

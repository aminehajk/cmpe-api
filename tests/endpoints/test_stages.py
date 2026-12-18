"""
Test module of /stages endpoints
"""

from fastapi import status

from ei.cmpe.cmpe_api.orm.types import RegionStageEnum


def test_fetch_stages(mock_astro_handler_get_user, mock_validate_jwt, headers, client):
    response = client.get("/stages", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= len(RegionStageEnum)

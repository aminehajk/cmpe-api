"""
Test module of admin/terraform/{stage}/workspaces/.../runs endpoints
"""

from fastapi import status


def test_apply_run(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_apply_run, stage, headers, client
):
    run_id = faker.word()
    comment = faker.sentence()
    stage = stage.value

    response = client.post(
        f"/admin/terraform/{stage}/runs/{run_id}/apply", params={"comment": comment}, headers=headers
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    assert not response.content
    mock_tfe_handler_apply_run.assert_called_with(run_id=run_id, comment=comment)


def test_cancel_run(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_cancel_run, stage, headers, client
):
    run_id = faker.word()
    comment = faker.sentence()
    stage = stage.value

    response = client.post(
        f"/admin/terraform/{stage}/runs/{run_id}/cancel", params={"comment": comment}, headers=headers
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    assert not response.content
    mock_tfe_handler_cancel_run.assert_called_with(run_id=run_id, comment=comment)


def test_get_run(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_get_run, stage, headers, client
):
    run_id = faker.word()
    stage = stage.value

    response = client.get(f"/admin/terraform/{stage}/runs/{run_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data

# tests/endpoints/test_teams.py
from fastapi import status


def test_fetch_teams(
    mocker,
    mock_validate_jwt,
    mock_astro_user,
    make_persoid,
    astro_team_in_db,
    headers,
    client,
):
    """GET /teams retourne les équipes de l'utilisateur présentes dans allowed_teams."""
    mock_astro_user([astro_team_in_db.name], astro_team_in_db.name)
    response = client.get("/teams", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    names = [t["name"] for t in response.json()]
    assert astro_team_in_db.name in names


def test_fetch_teams_excludes_teams_not_in_allowed(
    mocker,
    mock_validate_jwt,
    mock_astro_user,
    make_persoid,
    make_team_code,
    astro_team_in_db,
    session,
    headers,
    client,
):
    """Une équipe Astro non présente dans allowed_teams n'apparaît pas dans la réponse."""
    from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD

    non_allowed_code = make_team_code()
    AstroTeamCRUD(session).add(non_allowed_code)
    session.commit()
    mock_astro_user(
        [astro_team_in_db.name, non_allowed_code],
        astro_team_in_db.name,
        effective_teams=[astro_team_in_db.name],  # ✅ Effective teams = seulement l'équipe allowed
    )
    response = client.get("/teams", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    names = [t["name"] for t in response.json()]
    assert astro_team_in_db.name in names
    assert non_allowed_code not in names


def test_fetch_teams_empty_when_no_astro_team(
    mocker,
    mock_validate_jwt,
    mock_astro_user,
    make_persoid,
    allowed_team_in_db,
    headers,
    client,
):
    """Si l'équipe du user est dans allowed_teams mais absente d'astro_teams, la liste est vide."""
    mock_astro_user([allowed_team_in_db.code], allowed_team_in_db.code)
    response = client.get("/teams", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []

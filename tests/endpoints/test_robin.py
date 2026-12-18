# tests/endpoints/test_robin.py
from fastapi import status


def test_fetch_robin_applications(
    mocker,
    mock_validate_jwt,
    mock_astro_user,
    make_persoid,
    astro_team_in_db,
    robin_application_in_db,
    headers,
    client,
):
    """GET /robins retourne les robins des équipes effective_teams de l'utilisateur."""
    mock_astro_user([astro_team_in_db.name], astro_team_in_db.name)

    response = client.get("/robins", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    names = [r["name"] for r in response.json()]
    assert robin_application_in_db.name in names


def test_fetch_robin_applications_excludes_non_allowed_team(
    mocker,
    mock_validate_jwt,
    mock_astro_user,
    make_persoid,
    make_team_code,
    session,
    astro_team_in_db,
    robin_application_in_db,
    headers,
    client,
):
    """Les robins d'une équipe non présente dans allowed_teams sont exclus."""
    from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD
    from ei.cmpe.cmpe_api.orm.crud.robin_application import RobinApplicationCRUD

    non_allowed_code = make_team_code()
    AstroTeamCRUD(session).add(non_allowed_code)
    non_allowed_robin = RobinApplicationCRUD(session).add(
        name=make_team_code(), description="non-allowed robin", astro_team_name=non_allowed_code
    )
    session.commit()

    # L'utilisateur appartient aux deux équipes, mais seule astro_team_in_db est allowed
    mock_astro_user(
        team_codes=[astro_team_in_db.name, non_allowed_code],
        official_team=astro_team_in_db.name,
    )

    response = client.get("/robins", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    names = [r["name"] for r in response.json()]
    assert robin_application_in_db.name in names
    assert non_allowed_robin.name not in names


def test_fetch_robins_empty_when_no_astro_team(
    mocker,
    mock_validate_jwt,
    mock_astro_user,
    make_persoid,
    allowed_team_in_db,
    headers,
    client,
):
    """Si l'équipe du user est dans allowed_teams mais absente d'astro_teams, /robins renvoie []."""
    mock_astro_user([allowed_team_in_db.code], allowed_team_in_db.code)

    response = client.get("/robins", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_get_user_context_returns_robins_for_member_team(
    mocker,
    mock_validate_jwt,
    astro_team_in_db,
    robin_application_in_db,
    mock_astro_user,
    make_persoid,
    headers,
    client,
):
    """GET /robins/context returns the robins of the user's member team."""
    mock_astro_user(
        team_codes=[astro_team_in_db.name],
        official_team=astro_team_in_db.name,
    )

    response = client.get("/robins/context", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    robin_names = [r["name"] for r in data["robins"]]
    assert robin_application_in_db.name in robin_names


def test_get_user_context_preserves_official_team(
    mocker,
    mock_validate_jwt,
    astro_team_in_db,
    robin_application_in_db,
    mock_astro_user,
    make_persoid,
    headers,
    client,
):
    """official_team in the response matches the user's MBRINT team."""
    mock_astro_user(
        team_codes=[astro_team_in_db.name],
        official_team=astro_team_in_db.name,
    )

    response = client.get("/robins/context", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["official_team"] == astro_team_in_db.name


def test_get_user_context_includes_robins_from_managed_teams(
    mocker,
    mock_validate_jwt,
    session,
    astro_team_in_db,
    robin_application_in_db,
    mock_astro_user,
    make_persoid,
    make_team_code,
    headers,
    client,
):
    """GET /robins/context returns robins from all teams, including managed sub-teams."""
    from ei.cmpe.cmpe_api.orm.crud import AllowedTeamCRUD, AstroTeamCRUD
    from ei.cmpe.cmpe_api.orm.crud.robin_application import RobinApplicationCRUD

    managed_code = make_team_code()
    AllowedTeamCRUD(session).add(managed_code)
    AstroTeamCRUD(session).add(managed_code)
    managed_robin = RobinApplicationCRUD(session).add(
        name=make_team_code(), description="managed sub-team robin", astro_team_name=managed_code
    )
    session.commit()

    mock_astro_user(
        team_codes=[astro_team_in_db.name, managed_code],
        official_team=astro_team_in_db.name,
    )

    response = client.get("/robins/context", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    robin_names = [r["name"] for r in response.json()["robins"]]
    assert robin_application_in_db.name in robin_names
    assert managed_robin.name in robin_names


def test_get_user_context_empty_robins_when_no_match(
    mocker,
    mock_validate_jwt,
    astro_team_in_db,
    mock_astro_user,
    make_persoid,
    make_team_code,
    headers,
    client,
):
    """GET /robins/context returns an empty robins list when no robins exist for the team."""
    mock_astro_user(
        team_codes=[astro_team_in_db.name],
        official_team=astro_team_in_db.name,
    )

    response = client.get("/robins/context", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["robins"] == []

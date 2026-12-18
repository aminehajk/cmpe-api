from collections.abc import Sequence

from sqlalchemy import select

from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import TeamToService


class TeamToServiceCRUD(CRUD[TeamToService]):
    def add(self, astro_team_name: str, service_id: int) -> TeamToService:
        """
        Create and add a entity TeamToService to the session / database
        Need to be committed afterward
        :param astro_team_name: name of the astro team to link to a service
        :param service_id: if od the service to link to an astro team
        :return: the entity TeamToService created
        """
        team_to_service = TeamToService(astro_team_name=astro_team_name, service_id=service_id)
        self.session.add(team_to_service)
        return team_to_service

    def fetch(self) -> Sequence[TeamToService]:
        """
        Fetch a list of entities TeamToService from the database
        :return: a list of entities TeamToService
        """
        query = select(TeamToService)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, astro_team_name: str, service_id: int) -> TeamToService | None:
        """
        Get one entity TeamToService, or none, from the database
        :param astro_team_name: name of the astro team
        :param service_id: id of the service
        :return: the entity TeamToService found, None otherwise
        """
        query = select(TeamToService)
        query = query.where(TeamToService.astro_team_name == astro_team_name)
        query = query.where(TeamToService.service_id == service_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()

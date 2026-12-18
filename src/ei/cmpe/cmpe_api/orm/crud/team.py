from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import AstroTeam


class AstroTeamCRUD(CRUD[AstroTeam]):
    def add(self, name: str) -> AstroTeam:
        """
        Create and add an astro team to the session / database
        Need to be committed afterward
        :param name: name of the astro team
        :return: the astro team created
        """
        astro_team = AstroTeam(name=name)
        self.session.add(astro_team)
        return astro_team

    def fetch(self, params: CustomParams | None = None) -> Page | Sequence[AstroTeam]:
        """
        Fetch a list of astro teams from the database
        :return: a list of astro teams
        """
        query = select(AstroTeam).order_by(asc(AstroTeam.name))
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def fetch_by_teams(self, teams: list[str], params: CustomParams | None = None) -> Page | Sequence[AstroTeam]:
        """
        Fetch astro teams whose name is in the given list.
        """
        query = select(AstroTeam).where(AstroTeam.name.in_(teams)).order_by(asc(AstroTeam.name))
        if params and params.size is not None:
            return paginate(self.session, query, params)
        return self.session.scalars(query).all()

    def get(self, name: str) -> AstroTeam | None:
        """
        Get one astro team, or none, from the database
        :param name: name of the astro team
        :return: the astro team found, None otherwise
        """
        query = select(AstroTeam).where(AstroTeam.name == name)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()

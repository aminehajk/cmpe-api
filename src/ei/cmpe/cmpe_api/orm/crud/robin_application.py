from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import RobinApplication


class RobinApplicationCRUD(CRUD[RobinApplication]):
    def add(self, name: str, description: str, astro_team_name: str) -> RobinApplication:
        """
        Create and add a robin application to the session / database
        Need to be committed afterward
        :param name: name of the robin application
        :param description: description of the robin application
        :param astro_team_name: name of the robin application name linked to the robin application
        :return: the robin application created
        """
        astro_team = RobinApplication(name=name, description=description, astro_team_name=astro_team_name)
        self.session.add(astro_team)
        return astro_team

    def fetch(
        self, astro_team_name: str | None = None, params: CustomParams | None = None
    ) -> Page | Sequence[RobinApplication]:
        """
        Fetch a list of robin applications from the database
        :param astro_team_name: filter on the astro_team_name attribute
        :return: a list of robin applications
        """
        query = select(RobinApplication).order_by(asc(RobinApplication.name))
        # Add filters
        query = self._add_filters(query, astro_team_name=astro_team_name)
        # query = self._filter_astro_team_name(query, astro_team_name)
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def fetch_by_teams(self, teams: list[str], params: CustomParams | None = None) -> Page | Sequence[RobinApplication]:
        """
        Fetch robin applications belonging to any of the given team codes.
        :param teams: list of astro_team_name codes to filter on
        :return: a list of robin applications
        """
        query = (
            select(RobinApplication)
            .where(RobinApplication.astro_team_name.in_(teams))
            .order_by(asc(RobinApplication.name))
        )
        if params and params.size is not None:
            return paginate(self.session, query, params)
        return self.session.scalars(query).all()

    def get(self, name: str) -> RobinApplication | None:
        """
        Get one robin application, or none, from the database
        :param name: name of the robin application
        :return: the robin application found, None otherwise
        """
        query = select(RobinApplication).where(RobinApplication.name == name)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()

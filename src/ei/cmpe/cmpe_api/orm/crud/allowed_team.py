from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import AllowedTeam


class AllowedTeamCRUD(CRUD[AllowedTeam]):
    def add(self, code: str) -> AllowedTeam:
        """
        Create and add an allowed team to the session / database
        Need to be committed afterward
        :param code: code of the allowed team
        :return: the allowed team created
        """
        allowed_team = AllowedTeam(code=code)
        self.session.add(allowed_team)
        return allowed_team

    def fetch(self, params: CustomParams | None = None) -> Page | Sequence[AllowedTeam]:
        """
        Fetch a list of allowed teams from the database
        :param params: CustomParams object containing page_size and page_number.
        :return: a list of allowed teams
        """
        query = select(AllowedTeam).order_by(asc(AllowedTeam.code))
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, code: str) -> AllowedTeam | None:
        """
        Get one allowed team, or none, from the database
        :param code: code of the allowed team to get
        :return: the allowed team found, None otherwise
        """
        query = select(AllowedTeam).where(AllowedTeam.code == code)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()

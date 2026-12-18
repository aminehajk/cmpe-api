"""
Module for the definition of ServiceHandler with user specific
methods and more
"""

from fastapi import HTTPException, status
from fastapi_pagination import Page

from ei.cmpe.cmpe_api.handlers.service.base import BaseServiceHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.models import Service
from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, StageEnum, ToolEnum
from ei.cmpe.cmpe_api.schemas import ServiceVariable, User


class ServiceHandler(BaseServiceHandler):
    """
    Handler of Project endpoints
    """

    @classmethod
    def check_if_team_allowed(cls, service: Service, teams: list[str]) -> bool:
        """
        Check if any teams in parameters is a allowed teams on the service
        :param service: service to check allowance
        :param teams: list of teams of the user
        :raises HTTPException: with code 403 if no user's teams match the service allowed teams
        :return: True if any user's teams match the service teams
        """
        for team in service.teams:
            if team.astro_team_name in teams:
                return True

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="User is not a member of an allowed teams on the service."
        )

    @classmethod
    def check_if_team_owner(cls, service: Service, teams: list[str]):
        """
        Check if any teams in parameters is the owner team of the service
        :param service: service to check ownership
        :param teams: list of teams of the user
        :raises HTTPException: with code 403 if no user's teams match the service owner team
        :return: True if any user's teams match the service owner team
        """
        if service.owner_team_name not in teams:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="No user's teams is an owner of the service."
            )

    def get_user_allowed_services(self, user: User) -> list[Service]:
        """
        Fetch the services that the user has access
        :param user:
        :return: list of services
        """
        user_teams = user.teams

        services: set[Service] = set()

        for team in user_teams:
            team_services = self.fetch_in_db(owner_team_name=team)
            services = services.union(set(team_services))  # type: ignore[arg-type]

        return list(services)

    def check_user_allowed(self, service: Service, user: User) -> Service:
        """
        Check if the user is allowed to access (read or write) the service in parameters
        :param service: service to check allowance
        :param user: user to check service access
        :raises HTTPException: with 404 code if the service is not found
        :raises HTTPException: with 403 code if no user's team match the owner of the service
        :raises HTTPException: with 403 code if no user's team match the allowed teams of the service
        :return: the service checked for the user
        """
        try:
            # Check if any user's team is owner of the service
            self.check_if_team_owner(service, user.teams)
        except HTTPException:
            # If not check if any user's team is allowed
            self.check_if_team_allowed(service, user.teams)
        return service

    def check_user_allowed_services(self, user_allowed_services: list[int], user_wanted_services: list[int]) -> None:
        # TODO Rework, if needed
        for wanted_service_id in user_wanted_services:
            if wanted_service_id in user_allowed_services:
                pass
            else:
                raise HTTPException(
                    detail=f"The service you requested with the id {wanted_service_id} is not allowed.",
                    status_code=status.HTTP_403_FORBIDDEN,
                )

    def get_user_service(self, service_id: int, user: User) -> Service:
        """
        Get a specific user service
        :param service_id: id of the service
        :param user: user to get the service from
        :raises HTTPException: with 404 code if the service is not found
        :raises HTTPException: with 403 code if no user's team match the owner of the service
        :raises HTTPException: with 403 code if no user's team match the allowed teams of the service
        :return: the user's service
        """
        service = self.get_in_db(service_id)
        return self.check_user_allowed(service, user)

    def check_repository_allowed(
        self,
        stage: StageEnum,
    ) -> bool:
        """
        Check if service is coming from a prd repository
        :param stage: stage to check allowance
        :raises HTTPException: with 403 code if the service is allowed
        :return: true if the service is allowed and HTTPException if not
        """
        if stage == StageEnum.PRD:
            return True
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Service stage not allowed.")

    def get_user_service_from_name(self, service_name: str, user: User) -> Service:
        """
        Get a list of services from a name and check if user is allowed to use at least one of the services
        :param service_name: name of the service
        :param user: user to get the service from
        :raises HTTPException: with 404 code if the service is not found
        :raises HTTPException: with 403 code if no user's team match the owner of the service
        :raises HTTPException: with 403 code if no user's team match the allowed teams of the service
        :return: the user's service
        """
        services = self.get_in_db_from_name(service_name)
        return self.check_user_allowed(services[0], user)

    def fetch_user_services(
        self,
        params: CustomParams,
        user: User,
        name: str | None = None,
        owner_team_name: str | None = None,  # TODO additional filter on the owner team name ?
        platform: PlatformEnum | None = None,
        service_category: CategoryEnum | None = None,
        pipeline: str | None = None,
        stage: StageEnum | None = None,
        tool: ToolEnum | None = None,
    ) -> Page[Service]:
        """
        Get all user allowed services
        :param user:
        :param name:
        :param owner_team_name:
        :param service_category: category of the service to filter on
        :param platform: platform to filter on
        :param stage: stage to filter on
        :param pipeline: repo pipeline to filter on
        :param tool: tool to filter on
        :return: list of services that the user has access to
        """
        services: set[Service] = set()
        for team in user.teams:
            team_services = self.fetch_in_db(
                name=name,
                owner_team_name=team,
                platform=platform,
                service_category=service_category,
                pipeline=pipeline,
                stage=stage,
                tool=tool,
            )
            services = services.union(set(team_services))  # type: ignore[arg-type]
        services_list = list(services)
        # Apply manual pagination using slicing
        start = (params.page - 1) * params.size
        end = start + params.size
        paginated_services = services_list[start:end]

        # Return as a Page object (or a dict if needed)
        return Page.create(paginated_services, total=len(services_list), params=params)

    def get_form(self, user: User, service_id: int) -> list[ServiceVariable]:
        """
        Get the template of a service
        :param user: user who make the query
        :param service_id: id of the service to get
        :raises HTTPException: with 404 code if the service is not found
        :raises HTTPException: with 403 code if no user's team match the owner of the service
        :raises HTTPException: with 403 code if no user's team match the allowed teams of the service
        :return: the template of a service
        """
        service = self.get_user_service(service_id, user)
        return [ServiceVariable(**item) for item in service.input_form]

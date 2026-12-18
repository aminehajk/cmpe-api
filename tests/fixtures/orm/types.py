"""
Module of definition of the orm types related fixtures
"""

from pytest import fixture

from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, ProjectTypeEnum, RegionStageEnum, StageEnum, ToolEnum


@fixture
def make_project_type(faker):
    def _make_project_type():
        return faker.random_element(list(ProjectTypeEnum))

    yield _make_project_type


@fixture
def platform(faker) -> PlatformEnum:
    yield faker.random_element(list(PlatformEnum))


@fixture
def project_type(faker) -> ProjectTypeEnum:
    yield faker.random_element(list(ProjectTypeEnum))


@fixture
def service_category(faker) -> CategoryEnum:
    yield faker.random_element(list(CategoryEnum))


@fixture
def service_stage(faker) -> StageEnum:
    yield faker.random_element(list(StageEnum))


@fixture
def stage(faker) -> RegionStageEnum:
    yield faker.random_element(list(RegionStageEnum))


@fixture
def tool(faker) -> ToolEnum:
    yield faker.random_element(list(ToolEnum))

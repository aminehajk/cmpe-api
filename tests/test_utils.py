"""
Test module for utility functions
"""

from pytest import mark

from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum
from ei.cmpe.cmpe_api.utils import build_form, build_form_element, build_project_name, build_variable_key


@mark.parametrize(
    "name,element_type,required,default,values",
    [
        ("platform", "string", True, False, []),
        ("platform", "string", False, False, []),
        ("platform", "boolean", False, True, []),
        ("platform", "integer", False, 1, []),
    ],
)
def test_build_form_element(name, element_type, required, default, values):
    element_name, element_detail = build_form_element(name, element_type, required, default, values)
    assert element_name == name
    assert element_detail

    if default:
        assert f" Default value is : {default}." in element_detail

    if required:
        assert f"A {element_type} is required here." in element_detail
    else:
        assert f"An optional {element_type}" in element_detail

    if values:
        assert f" Accepted values are: {values}." in element_detail


def test_build_form(faker, input_form):
    form = build_form(input_form.get("template"))
    for form_value in input_form.get("template"):
        name = form_value.get("name")
        assert name in form


def test_build_project_name_app(faker):
    project_type_name = ProjectTypeEnum.ROBIN
    responsible_team_name = faker.name()
    responsible_robin_name = faker.bothify("#?##").upper()
    suffix = faker.word()

    project_name = build_project_name(project_type_name, responsible_team_name, responsible_robin_name, suffix)
    assert project_name == "R-" + responsible_robin_name + "-" + suffix


def test_build_project_name_team(faker):
    project_type_name = ProjectTypeEnum.TEAM
    responsible_team_name = faker.name()
    responsible_robin_name = faker.bothify("#?##").upper()
    suffix = faker.word()

    project_name = build_project_name(project_type_name, responsible_team_name, responsible_robin_name, suffix)
    assert project_name == "T-" + responsible_team_name + "-" + suffix


def test_build_variable_key(faker):
    service = faker.word()
    name = faker.word()

    variable_key = build_variable_key(service, name)
    assert variable_key == f"{service}_{name}"

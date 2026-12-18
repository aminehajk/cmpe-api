"""
Test module of Project base pydantic schemas
"""

from pydantic import ValidationError
from pytest import raises

from ei.cmpe.cmpe_api.lib.terraform.schemas.project import ProjectAttributesCommon


class TestProjectAttributesCommon:
    def test_model_validate_true(self, faker):
        name = faker.bothify("#### #### #####")
        description = faker.sentence()

        project_attributes = ProjectAttributesCommon.model_validate({"name": name, "description": description})
        assert project_attributes.name == name
        assert project_attributes.description == description

    def test_model_validate_false(self, faker):
        name = faker.bothify(" ########")
        description = faker.sentence()

        with raises(ValidationError):
            _ = ProjectAttributesCommon.model_validate({"name": name, "description": description})

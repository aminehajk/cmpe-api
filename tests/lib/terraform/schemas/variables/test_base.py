"""
Test module of bWorkspaceVariable base pydantic schemas
"""

from pydantic import ValidationError
from pytest import raises

from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.base import WorkspaceVariableAttributesCommon


class TestWorkspaceVariableAttributesCommon:
    def test_model_validate_true(self, faker):
        category = faker.random_element(["terraform", "env"])
        description = faker.sentence()
        hcl = faker.boolean()
        key = faker.bothify("####_?")
        sensitive = faker.boolean()
        value = faker.word()

        workspace_variable_attributes = WorkspaceVariableAttributesCommon.model_validate(
            {
                "category": category,
                "description": description,
                "hcl": hcl,
                "key": key,
                "sensitive": sensitive,
                "value": value,
            }
        )
        assert workspace_variable_attributes.category == category
        assert workspace_variable_attributes.description == description
        assert workspace_variable_attributes.hcl == hcl
        assert workspace_variable_attributes.key == key
        assert workspace_variable_attributes.sensitive == sensitive
        assert workspace_variable_attributes.value == value

    def test_model_validate_false(self, faker):
        category = faker.random_element(["terraform", "env"])
        description = faker.sentence()
        hcl = faker.boolean()
        key = faker.bothify("#### ?")
        sensitive = faker.boolean()
        value = faker.word()

        with raises(ValidationError):
            _ = WorkspaceVariableAttributesCommon.model_validate(
                {
                    "category": category,
                    "description": description,
                    "hcl": hcl,
                    "key": key,
                    "sensitive": sensitive,
                    "value": value,
                }
            )

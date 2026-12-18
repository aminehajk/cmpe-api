"""
Test module of WorkspaceVariable pydantic schemas for output
"""

from pydantic import ValidationError
from pytest import fixture, raises

from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.base import WorkspaceVariableAttributesCommon
from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.output import WorkspaceVariable


class TestWorkspaceVariable:
    @fixture
    def workspace_variable(self, faker) -> WorkspaceVariable:
        yield WorkspaceVariable.model_validate(
            {
                "id": faker.word(),
                "type": "vars",
                "attributes": {
                    "category": faker.random_element(["terraform", "env"]),
                    "description": faker.sentence(),
                    "hcl": faker.boolean(),
                    "key": faker.bothify("####_?"),
                    "sensitive": faker.boolean(),
                    "value": faker.word(),
                },
            }
        )

    def test_hcl(self, workspace_variable):
        assert workspace_variable.hcl == workspace_variable.attributes.hcl

    def test_key(self, workspace_variable):
        assert workspace_variable.key == workspace_variable.attributes.key

    def test_value(self, workspace_variable):
        assert workspace_variable.value == workspace_variable.attributes.value

    def test_model_validate_true(self, faker):
        workspace_variable_id = faker.word()
        category = faker.random_element(["terraform", "env"])
        description = faker.sentence()
        hcl = faker.boolean()
        key = faker.bothify("####_?")
        sensitive = faker.boolean()
        value = faker.word()

        workspace_variable = WorkspaceVariable.model_validate(
            {
                "id": workspace_variable_id,
                "type": "vars",
                "attributes": {
                    "category": category,
                    "description": description,
                    "hcl": hcl,
                    "key": key,
                    "sensitive": sensitive,
                    "value": value,
                },
            }
        )
        assert workspace_variable.type == "vars"
        assert isinstance(workspace_variable.attributes, WorkspaceVariableAttributesCommon)

    def test_model_validate_false(self, faker):
        workspace_variable_id = faker.word()
        category = faker.random_element(["terraform", "env"])
        description = faker.sentence()
        hcl = faker.boolean()
        key = faker.bothify("#### ?")
        sensitive = faker.boolean()
        value = faker.word()

        with raises(ValidationError):
            _ = WorkspaceVariable.model_validate(
                {
                    "id": workspace_variable_id,
                    "type": "projects",
                    "attributes": {
                        "category": category,
                        "description": description,
                        "hcl": hcl,
                        "key": key,
                        "sensitive": sensitive,
                        "value": value,
                    },
                }
            )

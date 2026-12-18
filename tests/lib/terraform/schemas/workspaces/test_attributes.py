"""
Test module of Workspace attributes pydantic schemas
"""

from pydantic import ValidationError
from pytest import raises

from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace.attributes import WorkspaceName


class TestWorkspaceName:
    def test_model_validate_true(self, faker):
        name = faker.word()

        workspace_name = WorkspaceName.model_validate({"name": name})
        assert workspace_name.name == name

    def test_model_validate_false(self, faker):
        name = faker.bothify(" ########")

        with raises(ValidationError):
            _ = WorkspaceName.model_validate(
                {
                    "name": name,
                }
            )

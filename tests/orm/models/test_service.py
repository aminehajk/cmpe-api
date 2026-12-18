"""
Test module of the model Service
"""

from sqlalchemy import text

from ei.cmpe.cmpe_api.orm.models import Service


class TestService:
    def test_init(self, faker, astro_team, platform, service_category, tool, make_service_input_form, service_stage):
        service_id = faker.random_int()
        name = faker.word()
        artifactory_url = faker.uri()
        version = faker.random_int()
        input_form = (make_service_input_form(),)
        pipeline = faker.word()

        service = Service(
            id=service_id,
            name=name,
            artifactory_url=artifactory_url,
            version=version,
            pipeline=pipeline,
            stage=service_stage,
            input_form=input_form,
            owner_team_name=astro_team.name,
            platform=platform,
            tool=tool,
            category=service_category,
        )

        assert service.id == service_id
        assert service.name == name
        assert service.artifactory_url == artifactory_url
        assert service.version == version
        assert service.pipeline == pipeline
        assert service.stage == service_stage
        assert service.input_form == input_form
        assert service.owner_team_name == astro_team.name
        assert service.platform == platform
        assert service.tool == tool
        assert service.category == service_category

    def test_enum_values_stored_as_values(self, session, service_in_db):
        """Vérifie que SQLAlchemy stocke le .value de l'enum (pas le .name)"""
        raw = session.execute(
            text("SELECT platform, tool, category FROM services WHERE id = :id"),
            {"id": service_in_db.id},
        ).fetchone()

        assert raw[0] == service_in_db.platform.value
        assert raw[1] == service_in_db.tool.value
        assert raw[2] == service_in_db.category.value

    def test_repr(self, service):
        service_str = service.__repr__()
        assert service_str == (
            "<Service("
            f"id={service.id}, "
            f"name={service.name}, "
            f"artifactory_url={service.artifactory_url}, "
            f"version={service.version}, "
            f"pipeline={service.pipeline}, "
            f"stage={service.stage}, "
            f"input_form={service.input_form}, "
            f"owner_team_name={service.owner_team_name}, "
            f"platform={service.platform}, "
            f"tool={service.tool}, "
            f"category={service.category}, "
            f"added_at={service.added_at}, "
            f"updated_at={service.updated_at}"
            ")>"
        )

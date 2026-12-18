"""
Test module of BaseServiceHandler
"""

from fastapi import HTTPException
from pytest import fixture, raises

from ei.cmpe.cmpe_api.handlers.service import BaseServiceHandler
from ei.cmpe.cmpe_api.schemas import ServiceWrite


class TestBaseServiceHandler:
    @fixture
    def base_service_handler(self, session, artifactory_handler) -> BaseServiceHandler:
        yield BaseServiceHandler(session=session, artifactory_handler=artifactory_handler)

    def test_create(
        self,
        faker,
        archive_path_1,
        astro_team_in_db,
        platform,
        tool,
        service_category,
        mock_artifactory_handler_get_archive,
        base_service_handler,
        service_stage,
    ):
        artifactory_url = str(archive_path_1)
        name = faker.word()
        team_name = astro_team_in_db.name
        version = faker.numerify(text="#.#.#")
        pipeline = faker.word()

        service = base_service_handler.create(
            payload=ServiceWrite(
                artifactory_url=artifactory_url,
                name=name,
                owner_team_name=astro_team_in_db.name,
                platform=platform,
                tool=tool,
                category=service_category,
                version=version,
                pipeline=pipeline,
                stage=service_stage,
            )
        )
        assert service.name == name
        assert service.artifactory_url == artifactory_url
        assert service.version == version
        assert service.input_form
        assert len(service.input_form) == 16
        assert service.owner_team_name == team_name
        assert service.platform == platform
        assert service.tool == tool
        assert service.category == service_category
        assert service.pipeline == pipeline
        assert service.stage == service_stage

    def test_create_from_archive(
        self,
        faker,
        archive_path_1,
        astro_team_in_db,
        platform,
        tool,
        service_category,
        mock_artifactory_handler_get_archive,
        base_service_handler,
        service_stage,
    ):
        artifactory_url = str(archive_path_1)
        name = faker.word()
        team_name = astro_team_in_db.name
        version = faker.numerify(text="#.#.#")
        pipeline = faker.word()

        service = base_service_handler.create_from_archive(
            payload=ServiceWrite(
                artifactory_url=artifactory_url,
                name=name,
                owner_team_name=astro_team_in_db.name,
                platform=platform,
                tool=tool,
                category=service_category,
                pipeline=pipeline,
                stage=service_stage,
                version=version,
            )
        )
        assert service.name == name
        assert service.artifactory_url == artifactory_url
        assert service.version == version
        assert service.input_form
        assert len(service.input_form) == 16
        assert service.owner_team_name == team_name
        assert service.platform == platform
        assert service.tool == tool
        assert service.category == service_category
        assert service.pipeline == pipeline
        assert service.stage == service_stage

    def test_create_in_db(
        self,
        faker,
        astro_team_in_db,
        platform,
        service_category,
        tool,
        make_service_input_form,
        service_crud,
        base_service_handler,
        service_stage,
    ):
        service_schema = ServiceWrite(
            name=faker.word()[:25],
            artifactory_url=faker.uri(),
            version=faker.word()[:6],
            input_form=make_service_input_form(),
            owner_team_name=astro_team_in_db.name,
            platform=platform,
            tool=tool,
            category=service_category,
            pipeline=faker.word(),
            stage=service_stage,
        )

        service_db = base_service_handler.create_in_db(service_schema)
        assert service_db.name == service_schema.name
        assert service_db.artifactory_url == service_schema.artifactory_url
        assert service_db.version == service_schema.version
        assert service_db.input_form == service_schema.input_form
        assert service_db.owner_team_name == service_schema.owner_team_name
        assert service_db.platform == service_schema.platform
        assert service_db.tool == service_schema.tool
        assert service_db.category == service_schema.category
        assert service_db.pipeline == service_schema.pipeline
        assert service_db.stage == service_schema.stage

        # Cleanup
        service_crud.delete(service_db)
        service_crud.commit()

    def test_create_in_db_duplicate(self, faker, service_in_db, make_service_input_form, base_service_handler):
        artifactory_url = faker.url()
        version = faker.numerify(text="v#.#.#")

        service_schema = ServiceWrite(
            name=service_in_db.name,
            artifactory_url=artifactory_url,
            version=service_in_db.version,
            input_form=make_service_input_form(),
            owner_team_name=service_in_db.owner_team_name,
            platform=service_in_db.platform,
            tool=service_in_db.tool,
            category=service_in_db.category,
            pipeline=service_in_db.pipeline,
            stage=service_in_db.stage,
        )

        with raises(HTTPException):
            base_service_handler.create_in_db(service_schema)

    def test_create_in_db_no_astro_team(
        self, faker, platform, service_category, tool, make_service_input_form, base_service_handler, service_stage
    ):
        artifactory_url = faker.url()
        version = faker.numerify(text="v#.#.#")
        pipeline = faker.word()

        service_schema = ServiceWrite(
            name=faker.word()[:25],
            artifactory_url=artifactory_url,
            version=version,
            input_form=make_service_input_form(),
            owner_team_name=faker.bothify("#?##").upper(),  # <----
            platform=platform,
            tool=tool,
            category=service_category,
            pipeline=pipeline,
            stage=service_stage,
        )

        with raises(HTTPException):
            base_service_handler.create_in_db(service_schema)

    def test_delete_in_db(self, service_in_db, service_crud, base_service_handler):
        base_service_handler.delete_in_db(service_in_db.id)
        assert not service_crud.get(service_in_db.id)

    def test_delete_in_db_not_found(self, faker, base_service_handler):
        with raises(HTTPException):
            base_service_handler.delete_in_db(faker.random_int())

    def test_fetch_in_db(self, service_in_db, base_service_handler):
        services = base_service_handler.fetch_in_db()
        assert services
        assert len(services) > 0
        assert service_in_db in services

    def test_fetch_in_db_owner_team_name(self, service_in_db, base_service_handler):
        services = base_service_handler.fetch_in_db(owner_team_name=service_in_db.owner_team_name)
        assert services
        assert len(services) > 0
        assert service_in_db in services

    def test_get_in_db(self, service_in_db, base_service_handler):
        service = base_service_handler.get_in_db(service_in_db.id)
        assert service.name == service_in_db.name
        assert service.artifactory_url == service_in_db.artifactory_url
        assert service.version == service_in_db.version
        assert service.pipeline == service_in_db.pipeline
        assert service.stage == service_in_db.stage
        assert service.input_form == service_in_db.input_form
        assert service.owner_team_name == service_in_db.owner_team_name
        assert service.platform == service_in_db.platform
        assert service.tool == service_in_db.tool
        assert service.category == service_in_db.category

    def test_get_in_db_not_found(self, faker, base_service_handler):
        with raises(HTTPException):
            base_service_handler.get_in_db(faker.random_int())

    def test_get_in_db_from_name(self, service_in_db, base_service_handler):
        services = base_service_handler.get_in_db_from_name(service_in_db.name)
        service = services[0]
        assert service.name == service_in_db.name
        assert service.artifactory_url == service_in_db.artifactory_url
        assert service.version == service_in_db.version
        assert service.pipeline == service_in_db.pipeline
        assert service.stage == service_in_db.stage
        assert service.input_form == service_in_db.input_form
        assert service.owner_team_name == service_in_db.owner_team_name
        assert service.platform == service_in_db.platform
        assert service.tool == service_in_db.tool
        assert service.category == service_in_db.category

    def test_get_in_db_not_found_from_name(self, faker, base_service_handler):
        with raises(HTTPException):
            base_service_handler.get_in_db_from_name(faker.word())

    def test_get_teams_in_db(self, astro_team_in_db, service_in_db, team_to_service_in_db, base_service_handler):
        teams = base_service_handler.get_teams_in_db(service_in_db.id)
        assert teams
        assert len(teams) > 0
        assert team_to_service_in_db in teams

    def test_get_teams_in_db_not_found(self, faker, base_service_handler):
        with raises(HTTPException):
            base_service_handler.get_in_db(faker.random_int())

    def test_update_in_db(self, faker, astro_team_in_db, service_in_db, make_service_input_form, base_service_handler):
        artifactory_url = faker.uri()
        version = faker.numerify(text="v#.#.#")

        service_schema = ServiceWrite(
            name=faker.word()[:25],
            artifactory_url=artifactory_url,
            version=version,
            input_form=make_service_input_form(),
            owner_team_name=astro_team_in_db.name,
            platform=service_in_db.platform,
            category=service_in_db.category,
            tool=service_in_db.tool,
            pipeline=service_in_db.pipeline,
            stage=service_in_db.stage,
        )

        service = base_service_handler.update_in_db(service_in_db.id, service_schema)

        assert service.name == service_schema.name
        assert service.artifactory_url == service_schema.artifactory_url
        assert service.version == service_schema.version
        assert service.input_form == service_schema.input_form
        assert service.owner_team_name == service_schema.owner_team_name
        assert service.platform == service_schema.platform
        assert service.tool == service_schema.tool
        assert service.category == service_schema.category
        assert service.pipeline == service_schema.pipeline
        assert service.stage == service_schema.stage

    def test_update_in_db_not_found(
        self,
        faker,
        service_in_db,
        make_service_input_form,
        base_service_handler,
    ):
        artifactory_url = faker.uri()
        version = faker.numerify(text="v#.#.#")

        service_schema = ServiceWrite(
            name=faker.word()[:25],
            artifactory_url=artifactory_url,
            version=version,
            input_form=make_service_input_form(),
            owner_team_name=service_in_db.owner_team_name,
            platform=service_in_db.platform,
            tool=service_in_db.tool,
            category=service_in_db.category,
            pipeline=service_in_db.pipeline,
            stage=service_in_db.stage,
        )

        with raises(HTTPException):
            base_service_handler.update_in_db(faker.random_int(), service_schema)

    def test_update_in_db_no_astro_team(
        self,
        faker,
        service_in_db,
        make_service_input_form,
        base_service_handler,
    ):
        artifactory_url = faker.uri()
        version = faker.numerify(text="v#.#.#")

        service_schema = ServiceWrite(
            name=faker.word()[:25],
            artifactory_url=artifactory_url,
            version=version,
            input_form=make_service_input_form(),
            owner_team_name=faker.bothify("#?##").upper(),
            platform=service_in_db.platform,
            tool=service_in_db.tool,
            category=service_in_db.category,
            pipeline=service_in_db.pipeline,
            stage=service_in_db.stage,
        )

        with raises(HTTPException):
            base_service_handler.update_in_db(service_in_db.id, service_schema)

    def test_get_service_versions(self, service_in_db, base_service_handler):
        services = base_service_handler.get_in_db_from_name(service_in_db.name)
        versions = base_service_handler.get_service_versions(service_in_db.name)
        versions_from_db = [service.version for service in services]
        for version in versions:
            assert version in versions_from_db
            assert isinstance(version, str)

    def test_get_service_versions_not_found(self, base_service_handler, faker):
        sname = faker.word()
        versions = base_service_handler.get_service_versions(sname)
        assert not versions

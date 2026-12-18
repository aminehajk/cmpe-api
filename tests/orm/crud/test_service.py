"""
Test module of ServiceCRUD
"""


class TestServiceCRUD:
    def test_add(self, session, faker, service_crud, astro_team, platform, tool, service_category, service_stage):
        name = faker.word()
        artifactory_url = faker.uri()
        version = faker.random_int()
        input_form = faker.json()
        pipeline = faker.word()

        service = service_crud.add(
            name=name,
            artifactory_url=artifactory_url,
            version=version,
            input_form=input_form,
            owner_team_name=astro_team.name,
            service_category=service_category,
            pipeline=pipeline,
            stage=service_stage,
            platform=platform,
            tool=tool,
        )
        assert service in session
        assert service.id is None  # Should be none, as not yet processed by the ORM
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
        session.flush()
        assert service.id is not None
        assert service.id > 0

    def test_delete(self, service_in_db, service_crud):
        service_crud.delete(service_in_db)
        service_crud.commit()
        service = service_crud.get(service_in_db.id)
        assert service is None

    def test_fetch(self, service_in_db, service_crud):
        services = service_crud.fetch()
        assert services
        assert service_in_db in services

    def test_fetch_empty(self, service_crud):
        services = service_crud.fetch()
        assert not services

    def test_fetch_astro_team_name(self, service_in_db, service_crud):
        services = service_crud.fetch(astro_team_name=service_in_db.owner_team_name)
        assert services
        assert service_in_db in services

    def test_fetch_name(self, service_in_db, service_crud):
        services = service_crud.fetch(name=service_in_db.name)
        assert services
        assert service_in_db in services

    def test_fetch_platform(self, service_in_db, service_crud):
        services = service_crud.fetch(platform=service_in_db.platform)
        assert services
        assert service_in_db in services

    def test_fetch_service_category(self, service_in_db, service_crud):
        services = service_crud.fetch(service_category=service_in_db.category)
        assert services
        assert service_in_db in services

    def test_fetch_tool(self, service_in_db, service_crud):
        services = service_crud.fetch(tool=service_in_db.tool)
        assert services
        assert service_in_db in services

    def test_get(self, service_in_db, service_crud):
        service = service_crud.get(service_in_db.id)
        assert service
        assert service.id == service_in_db.id
        assert service.name == service_in_db.name
        assert service.artifactory_url == service_in_db.artifactory_url
        assert service.version == service_in_db.version
        assert service.input_form == service_in_db.input_form
        assert service.owner_team_name == service_in_db.owner_team_name
        assert service.platform == service_in_db.platform
        assert service.tool == service_in_db.tool
        assert service.category == service_in_db.category
        assert service.pipeline == service_in_db.pipeline
        assert service.stage == service_in_db.stage

    def test_get_from_name(self, service_in_db, service_crud):
        services = service_crud.get_from_name(service_in_db.name)
        service = services[0]
        assert services
        assert service.id == service_in_db.id
        assert service.name == service_in_db.name
        assert service.artifactory_url == service_in_db.artifactory_url
        assert service.version == service_in_db.version
        assert service.input_form == service_in_db.input_form
        assert service.owner_team_name == service_in_db.owner_team_name
        assert service.platform == service_in_db.platform
        assert service.tool == service_in_db.tool
        assert service.category == service_in_db.category
        assert service.pipeline == service_in_db.pipeline
        assert service.stage == service_in_db.stage

    def test_get_from_name_and_version(self, service_in_db, service_crud):
        service = service_crud.get_from_name_and_version(service_in_db.name, service_in_db.version)
        assert service
        assert service.name == service_in_db.name
        assert service.version == service_in_db.version

    def test_get_from_name_and_version_not_found(self, faker, service_crud):
        name = faker.word()
        version = faker.word()[:6]
        service = service_crud.get_from_name_and_version(name, version)
        assert service is None

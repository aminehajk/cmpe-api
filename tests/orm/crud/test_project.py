"""
Test module for ProjectCRUD
"""


class TestProjectCRUD:
    def test_add(
        self, session, faker, project_crud, astro_team_in_db, robin_application_in_db, project_type, make_persoid
    ):
        name = faker.word()
        suffix = faker.word()
        description = faker.sentence()
        created_by = make_persoid()
        administration_group = faker.word()
        distribution_list = faker.word()
        ad_organizational_unit = faker.word()
        ci_service_account = faker.word()

        project = project_crud.add(
            name=name,
            suffix=suffix,
            description=description,
            created_by=created_by,
            last_updated_by=created_by,
            administration_group=administration_group,
            distribution_list=distribution_list,
            ad_organizational_unit=ad_organizational_unit,
            ci_service_account=ci_service_account,
            responsible_team_name=astro_team_in_db.name,
            responsible_robin_name=robin_application_in_db.name,
            project_type=project_type,
        )
        assert project in session
        assert project.id is None  # Should be none, as not yet processed by the ORM
        assert project.name == name
        assert project.suffix == suffix
        assert project.description == description
        assert project.created_by == created_by
        assert project.last_updated_by == created_by
        assert project.administration_group == administration_group
        assert project.distribution_list == distribution_list
        assert project.ad_organizational_unit == ad_organizational_unit
        assert project.ci_service_account == ci_service_account
        assert project.deleted is None
        assert project.responsible_team_name == astro_team_in_db.name
        assert project.responsible_robin_name == robin_application_in_db.name
        assert project.type == project.type

    def test_delete(self, project_in_db, project_crud):
        project_crud.delete(project_in_db)
        project_crud.commit()
        project = project_crud.get(project_in_db.id)
        assert project is None

    def test_fetch(self, project_in_db, project_crud):
        projects = project_crud.fetch()
        assert projects
        assert project_in_db in projects

    def test_fetch_empty(self, project_crud):
        projects = project_crud.fetch()
        assert not projects

    def test_fetch_deleted_false(self, project_in_db, project_crud):
        projects = project_crud.fetch(deleted=False)
        assert projects
        assert project_in_db in projects

    def test_fetch_deleted_true(self, session, project_in_db, project_crud):
        projects = project_crud.fetch(deleted=True)
        assert not projects

    def test_fetch_name(self, project_in_db, project_crud):
        projects = project_crud.fetch(name=project_in_db.name)
        assert projects
        assert project_in_db in projects

    def test_fetch_project_type(self, project_in_db, project_crud):
        projects = project_crud.fetch(project_type=project_in_db.type)
        assert projects
        assert project_in_db in projects

    def test_fetch_responsible_team_name(self, project_in_db, project_crud):
        projects = project_crud.fetch(responsible_team_name=project_in_db.responsible_team_name)
        assert projects
        assert project_in_db in projects

    def test_fetch_responsible_robin_name(self, project_in_db, project_crud):
        projects = project_crud.fetch(responsible_robin_name=project_in_db.responsible_robin_name)
        assert projects
        assert project_in_db in projects

    def test_fetch_suffix(self, project_in_db, project_crud):
        projects = project_crud.fetch(suffix=project_in_db.suffix)
        assert projects
        assert project_in_db in projects

    def test_fetch_administration_group(self, project_in_db, project_crud):
        projects = project_crud.fetch(administration_group=project_in_db.administration_group)
        assert projects
        assert project_in_db in projects

    def test_fetch_distribution_list(self, project_in_db, project_crud):
        projects = project_crud.fetch(distribution_list=project_in_db.distribution_list)
        assert projects
        assert project_in_db in projects

    def test_fetch_ad_organizational_unit(self, project_in_db, project_crud):
        projects = project_crud.fetch(ad_organizational_unit=project_in_db.ad_organizational_unit)
        assert projects
        assert project_in_db in projects

    def test_fetch_ci_service_account(self, project_in_db, project_crud):
        projects = project_crud.fetch(ci_service_account=project_in_db.ci_service_account)
        assert projects
        assert project_in_db in projects

    def test_get(self, project_in_db, project_crud):
        project = project_crud.get(project_in_db.id)
        assert project
        assert project.id == project_in_db.id

    def test_get_from_name(self, project_in_db, project_crud):
        project = project_crud.get_from_name(project_in_db.name)
        assert project
        assert project.id == project_in_db.id

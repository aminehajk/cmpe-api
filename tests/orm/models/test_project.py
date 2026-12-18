"""
Test module for the Project model
"""

from ei.cmpe.cmpe_api.orm.models import Project


class TestProject:
    def test_init(self, faker, astro_team, robin_application, project_type, make_persoid):
        project_id = faker.random_int()
        name = faker.word()
        suffix = faker.word()
        administration_group = faker.word()
        distribution_list = faker.word()
        ad_organizational_unit = faker.word()
        ci_service_account = faker.word()
        description = faker.sentence()
        created_by = make_persoid()
        last_updated_by = make_persoid()
        added_at = faker.date_time()
        updated_at = faker.date_time()
        deleted = faker.boolean()

        project = Project(
            id=project_id,
            name=name,
            suffix=suffix,
            description=description,
            administration_group=administration_group,
            distribution_list=distribution_list,
            ad_organizational_unit=ad_organizational_unit,
            ci_service_account=ci_service_account,
            created_by=created_by,
            last_updated_by=last_updated_by,
            added_at=added_at,
            updated_at=updated_at,
            deleted=deleted,
            responsible_team_name=astro_team.name,
            responsible_robin_name=robin_application.name,
            type=project_type,
        )

        assert project.id == project_id
        assert project.name == name
        assert project.suffix == suffix
        assert project.created_by == created_by
        assert project.last_updated_by == last_updated_by
        assert project.description == description
        assert project.administration_group == administration_group
        assert project.distribution_list == distribution_list
        assert project.ad_organizational_unit == ad_organizational_unit
        assert project.ci_service_account == ci_service_account
        assert project.added_at == added_at
        assert project.updated_at == updated_at
        assert project.deleted == deleted
        assert project.responsible_team_name == astro_team.name
        assert project.responsible_robin_name == robin_application.name
        assert project.type == project_type

    def test_repr(self, project):
        project_str = project.__repr__()
        assert project_str == (
            "<Project("
            f"id={project.id}, "
            f"name={project.name}, "
            f"suffix={project.suffix}, "
            f"description={project.description}, "
            f"created_by={project.created_by}, "
            f"last_updated_by={project.last_updated_by}, "
            f"administration_group={project.administration_group}, "
            f"distribution_list={project.distribution_list}, "
            f"ad_organizational_unit={project.ad_organizational_unit}, "
            f"ci_service_account={project.ci_service_account}, "
            f"type={project.type}, "
            f"added_at={project.added_at}, "
            f"updated_at={project.updated_at}, "
            f"deleted={project.deleted}"
            ")>"
        )

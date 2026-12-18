from typing import Optional, Sequence

from pytest import fail, fixture, raises

from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import AllowedTeam


class TestCRUD:
    @fixture
    def generic_crud(self, session):
        class MyCRUD(CRUD[AllowedTeam]):
            def add(self, *args, **params) -> AllowedTeam:
                pass

            def fetch(self, *args, **kwargs) -> Sequence[AllowedTeam]:
                pass

            def get(self, *args, **kwargs) -> Optional[AllowedTeam]:
                pass

        yield MyCRUD(session)

    @fixture
    def entity(self, session, make_team_code) -> AllowedTeam:
        entity = AllowedTeam(code=make_team_code())
        session.add(entity)
        session.commit()

        yield entity

        session.delete(entity)
        session.commit()

    def test_init(self, session):
        with raises(TypeError):
            CRUD(session=session)

    def test_add(self, generic_crud):
        try:
            generic_crud.add()
        except Exception as e:
            fail(f"Unexpected exceptiob : {e}")

    def test_delete(self, session, generic_crud, entity):
        generic_crud.delete(entity)
        assert entity in session.deleted

    def test_fetch(self, generic_crud):
        try:
            generic_crud.fetch()
        except Exception as e:
            fail(f"Unexpected exceptiob : {e}")

    def test_get(self, generic_crud):
        try:
            generic_crud.get()
        except Exception as e:
            fail(f"Unexpected exceptiob : {e}")

    def test_commit(self, mock_commit, generic_crud):
        generic_crud.commit()
        assert mock_commit.call_count == 1

    def test_flush(self, mock_flush, generic_crud):
        generic_crud.flush()
        assert mock_flush.call_count == 1

    def test_rollback(self, mock_rollback, session, generic_crud):
        generic_crud.rollback()
        assert mock_rollback.call_count == 1

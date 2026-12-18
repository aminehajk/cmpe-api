from ei.cmpe.cmpe_api.security.level import SecurityLevel


class TestSecurityLevel:
    def test_lt(self):
        assert SecurityLevel.ANONYMOUS < SecurityLevel.USER < SecurityLevel.ADMIN

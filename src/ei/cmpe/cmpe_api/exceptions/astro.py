class AstroException(Exception):
    pass


class AstroUserBadFormatError(AstroException):
    def __init__(self, persoid):
        self.persoid = persoid
        # self.message = f"Persoid {persoid} is not valid (should match [A-Z]{{1,8}})"
        # super().__init__(self.message)


class AstroUserNotFoundException(AstroException):
    def __init__(self, persoid):
        self.persoid = persoid
        self.message = f"Persoid {persoid} is not valid (should match [A-Z]{{1,8}})"

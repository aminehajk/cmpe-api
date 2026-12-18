"""
Module fo definition of base or abstract schemas used throughout the schemas
"""

from ei.cmpe.cmpe_api.schemas.attributes import AddedAt, UpdatedAt


class BaseRead(UpdatedAt, AddedAt):
    """
    Base schema model with attributes :
        - added_at : date of addition
        - updated_at: date of last update
    """

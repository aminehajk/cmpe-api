"""
`environments.py` module define the various environments used for the project
as an enum
"""

from enum import Enum


class Environment(Enum):
    LOCAL = "LOCAL"
    # Dev environments
    DEV = "DEV"
    # Integration environments
    SIT = "SIT"
    # Recette / Qualification environments
    UAT = "UAT"
    # Productions environments
    PRD = "PRD"

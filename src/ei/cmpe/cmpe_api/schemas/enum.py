"""
Module of definition of the enum used only in schemas, and not related to
orm models
"""

from enum import Enum


class ArtifactFileEnum(str, Enum):
    MAIN_TF = "main.tf"
    PROVIDERS_TF = "providers.tf"
    VARIABLES_TF = "variables.tf"

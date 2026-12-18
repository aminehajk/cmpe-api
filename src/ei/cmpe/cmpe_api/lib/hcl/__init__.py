"""
Module of definition of classes for the management of HCL types files :
    - "main.tf"
    - "providers.tf"
    - "terraform.tfvars"
    - "variables.tf"
"""

from ei.cmpe.cmpe_api.lib.hcl.builder import HCLBuilder
from ei.cmpe.cmpe_api.lib.hcl.reader import HCLReader, parse_terraform_type
from ei.cmpe.cmpe_api.lib.hcl.writer import HCLWriter

__all__ = ["HCLBuilder", "HCLReader", "HCLWriter", "parse_terraform_type"]

"""
Module for fixtures related to Service
"""

import json
from typing import Dict, List

from pytest import fixture


@fixture()
def service_template() -> List[Dict]:
    yield [
        {
            "name": "region",
            "type": "string",
            "required": True,
            "description": "The region",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "stage",
            "type": "string",
            "required": True,
            "description": "The stage",
            "default": "",
            "values": ["sdev", "ssit"],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "deployment_description",
            "type": "string",
            "required": True,
            "description": "Deployment description to be used in vRA deployment",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "project",
            "type": "string",
            "required": True,
            "description": "vRealize project name. Example: r-vano",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "environment",
            "type": "string",
            "required": False,
            "description": "Environement to deploy the vm",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "appteam",
            "type": "string",
            "required": True,
            "description": "Specify the team responsible for the application part. Example: PTEC3P10@e-i.com",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "vmdesc",
            "type": "string",
            "required": True,
            "description": "Virtual machine description will be used in WKIT/RTOS cards",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "suffix",
            "type": "string",
            "required": True,
            "description": "The free field is 10-chars long and is used in the VM name.",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "flavor",
            "type": "string",
            "required": True,
            "description": "Flavor sizing",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "sla",
            "type": "string",
            "required": True,
            "description": "SLA level (please refer to flavor docs)",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "wsus_group",
            "type": "string",
            "required": True,
            "description": "This will plan update installations on the specified week, day and hour. (please refer to WSUS docs)",
            "default": "",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
        {
            "name": "disks",
            "type": "list object",
            "required": False,
            "description": "",
            "default": [],
            "values": [],
            "sensitive": False,
            "hcl": True,
        },
        {
            "name": "bem",
            "type": "string",
            "required": False,
            "description": "Bem selection for the vm",
            "default": "bem production",
            "values": [],
            "sensitive": False,
            "hcl": False,
        },
    ]


@fixture
def service_request(faker, make_team_code):
    yield {
        "w2k22-1": {
            "region": faker.country(),
            "stage": "dev",
            "deployment_description": faker.sentence(),
            "project": "r-cmpa",
            "environment": "default",
            "appteam": make_team_code(),
            "vmdesc": faker.sentence(),
            "suffix": faker.word(),
            "flavor": "m1.medium",
            "sla": "core",
            "wsus_group": "WSUS-AUTRES-DOWNLOAD-SSL",
            "disks": json.dumps([{"label": "test", "size": 10, "datastore": "test"}]),
            "bem": "no supervision",
        }
    }

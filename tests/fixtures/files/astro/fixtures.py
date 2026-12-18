import json
from typing import Dict

from pytest import fixture


@fixture
def astro_structure_from_origin_code_json() -> Dict:
    with open("./tests/fixtures/files/astro/structure_from_origin_code.json") as f:
        data = json.load(f)
    yield data

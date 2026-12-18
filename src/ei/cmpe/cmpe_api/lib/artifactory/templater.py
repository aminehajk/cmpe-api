"""
Templaters are using Jinja2 package.
For additional informations or knowledges :
- Jinja2 Documentation : https://jinja.palletsprojects.com/en/3.1.x/
- hopefully, a good tutorial : https://ttl255.com/jinja2-tutorial-part-1-introduction-and-variable-substitution/
"""

from typing import Any

from jinja2 import Environment, PackageLoader


class ArtifactoryProvidersTemplater:
    def __init__(self):
        self.environment = Environment(loader=PackageLoader("ei.cmpe.cmpe_api"))
        self._template = self.environment.get_template("providers.tf")

    def template(self):
        return self._template

    def render(self, required_providers: dict[str, dict[str, Any]], local_providers: dict[str, dict[str, Any]]) -> str:
        return self._template.render(required_providers=required_providers, local_providers=local_providers)

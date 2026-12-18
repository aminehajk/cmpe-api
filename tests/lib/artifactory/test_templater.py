from typing import Any, Dict

from pytest import fail, fixture

from ei.cmpe.cmpe_api.lib.artifactory.templater import ArtifactoryProvidersTemplater


class TestProviderTemplater:
    @fixture
    def provider_templater(self) -> ArtifactoryProvidersTemplater:
        yield ArtifactoryProvidersTemplater()

    @fixture
    def required_providers(self) -> Dict[str, Dict[str, Any]]:
        yield {
            "vra": {"source": "pathtotfe.cm-cic.fr/ei-cloud/vra", "version": "0.4.1"},
            "random": {"source": "pathtotfe.cm-cic.fr/ei-cloud/random", "version": "3.3.2"},
        }

    @fixture
    def local_providers(self) -> Dict[str, Dict[str, Any]]:
        yield {"vra": {"insecure": False}}

    def test_init(self):
        provider_templater = ArtifactoryProvidersTemplater()
        assert provider_templater.environment
        assert provider_templater._template

    def test_render(self, provider_templater, local_providers, required_providers):
        try:
            provider_tf = provider_templater.render(
                required_providers=required_providers, local_providers=local_providers
            )
        except Exception as e:
            fail(f"Unexpected Exception : {e}")
        assert provider_tf

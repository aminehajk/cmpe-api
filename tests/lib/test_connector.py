"""
Test module of Connector
"""

from ei.cmpe.cmpe_api.lib.connector import Connector


class TestConnector:
    def test_init(self, faker):
        url = faker.url()
        connector = Connector(url)
        assert connector.root_url == url

    def test_headers(self, connector):
        assert connector.headers == {}

    def test_build_headers(self, faker, connector):
        init_headers = faker.pydict(nb_elements=2)
        headers = connector._build_headers(init_headers)
        for key, value in init_headers.items():
            assert key in headers
            assert headers[key] == value

    def test_build_url_additional_url(self, faker, connector):
        url = faker.uri_path()
        complete_url = connector._build_url(url)
        assert complete_url == connector.root_url + url

    def test_build_url_no_additional_url(self, faker, connector):
        url = connector._build_url()
        assert url == connector.root_url

    def test_delete(self, mock_requests_delete, connector):
        connector.delete()

        mock_requests_delete.assert_called_once()
        mock_requests_delete.assert_called_with(url=connector.root_url, headers={})

    def test_delete_additional_url(self, mock_requests_delete, faker, connector):
        url = faker.uri_path()
        connector.delete(url=url)

        mock_requests_delete.assert_called_once()
        mock_requests_delete.assert_called_with(url=connector.root_url + url, headers={})

    def test_delete_headers(self, mock_requests_delete, faker, connector):
        headers = faker.pydict(nb_elements=2)
        connector.delete(headers=headers)

        mock_requests_delete.assert_called_once()
        mock_requests_delete.assert_called_with(url=connector.root_url, headers=headers)

    def test_get(self, mock_requests_get, connector):
        connector.get()

        mock_requests_get.assert_called_once()
        mock_requests_get.assert_called_with(url=connector.root_url, params=None, headers={}, stream=None)

    def test_get_additional_url(self, mock_requests_get, faker, connector):
        url = faker.uri_path()
        connector.get(url=url)

        mock_requests_get.assert_called_once()
        mock_requests_get.assert_called_with(url=connector.root_url + url, params=None, headers={}, stream=None)

    def test_get_headers(self, mock_requests_get, faker, connector):
        headers = faker.pydict(nb_elements=2)
        connector.get(headers=headers)

        mock_requests_get.assert_called_once()
        mock_requests_get.assert_called_with(url=connector.root_url, params=None, headers=headers, stream=None)

    def test_get_params(self, mock_requests_get, faker, connector):
        params = faker.pydict(nb_elements=2)
        connector.get(params=params)

        mock_requests_get.assert_called_once()
        mock_requests_get.assert_called_with(url=connector.root_url, params=params, headers={}, stream=None)

    def test_get_stream(self, mock_requests_get, faker, connector):
        stream = faker.boolean()
        connector.get(stream=stream)

        mock_requests_get.assert_called_once()
        mock_requests_get.assert_called_with(url=connector.root_url, params=None, headers={}, stream=stream)

    def test_patch(self, mock_requests_patch, connector):
        connector.patch()

        mock_requests_patch.assert_called_once()
        mock_requests_patch.assert_called_with(url=connector.root_url, data=None, json=None, headers={})

    def test_patch_additional_url(self, mock_requests_patch, faker, connector):
        url = faker.uri_path()
        connector.patch(url=url)

        mock_requests_patch.assert_called_once()
        mock_requests_patch.assert_called_with(url=connector.root_url + url, data=None, json=None, headers={})

    def test_patch_data(self, mock_requests_patch, faker, connector):
        data = faker.pylist()
        connector.patch(data=data)

        mock_requests_patch.assert_called_once()
        mock_requests_patch.assert_called_with(url=connector.root_url, data=data, json=None, headers={})

    def test_patch_headers(self, mock_requests_patch, faker, connector):
        headers = faker.pydict(nb_elements=2)
        connector.patch(headers=headers)

        mock_requests_patch.assert_called_once()
        mock_requests_patch.assert_called_with(url=connector.root_url, data=None, json=None, headers=headers)

    def test_patch_json(self, mock_requests_patch, faker, connector):
        json = faker.pydict()
        connector.patch(json=json)

        mock_requests_patch.assert_called_once()
        mock_requests_patch.assert_called_with(url=connector.root_url, data=None, json=json, headers={})

    def test_post(self, mock_requests_post, connector):
        connector.post()

        mock_requests_post.assert_called_once()
        mock_requests_post.assert_called_with(url=connector.root_url, data=None, json=None, files=None, headers={})

    def test_post_additional_url(self, mock_requests_post, faker, connector):
        url = faker.uri_path()
        connector.post(url=url)

        mock_requests_post.assert_called_once()
        mock_requests_post.assert_called_with(
            url=connector.root_url + url, data=None, json=None, files=None, headers={}
        )

    def test_post_data(self, mock_requests_post, faker, connector):
        data = faker.pylist()
        connector.post(data=data)

        mock_requests_post.assert_called_once()
        mock_requests_post.assert_called_with(url=connector.root_url, data=data, json=None, files=None, headers={})

    def test_post_files(self, mock_requests_post, faker, connector):
        files = {faker.file_name(): faker.binary(length=8)}
        connector.post(files=files)

        mock_requests_post.assert_called_once()
        mock_requests_post.assert_called_with(url=connector.root_url, data=None, json=None, files=files, headers={})

    def test_post_headers(self, mock_requests_post, faker, connector):
        headers = faker.pydict(nb_elements=2)
        connector.post(headers=headers)

        mock_requests_post.assert_called_once()
        mock_requests_post.assert_called_with(url=connector.root_url, data=None, json=None, files=None, headers=headers)

    def test_post_json(self, mock_requests_post, faker, connector):
        json = faker.pydict()
        connector.post(json=json)

        mock_requests_post.assert_called_once()
        mock_requests_post.assert_called_with(url=connector.root_url, data=None, files=None, json=json, headers={})

    def test_put(self, mock_requests_put, connector):
        connector.put()

        mock_requests_put.assert_called_once()
        mock_requests_put.assert_called_with(
            url=connector.root_url, data=None, json=None, params=None, files=None, headers={}
        )

    def test_put_additional_url(self, mock_requests_put, faker, connector):
        url = faker.uri_path()
        connector.put(url=url)

        mock_requests_put.assert_called_once()
        mock_requests_put.assert_called_with(
            url=connector.root_url + url, data=None, json=None, params=None, files=None, headers={}
        )

    def test_put_data(self, mock_requests_put, faker, connector):
        data = faker.pylist()
        connector.put(data=data)

        mock_requests_put.assert_called_once()
        mock_requests_put.assert_called_with(
            url=connector.root_url, data=data, json=None, params=None, files=None, headers={}
        )

    def test_put_files(self, mock_requests_put, faker, connector):
        files = {faker.file_name(): faker.binary(length=8)}
        connector.put(files=files)

        mock_requests_put.assert_called_once()
        mock_requests_put.assert_called_with(
            url=connector.root_url, data=None, json=None, params=None, files=files, headers={}
        )

    def test_put_headers(self, mock_requests_put, faker, connector):
        headers = faker.pydict(nb_elements=2)
        connector.put(headers=headers)

        mock_requests_put.assert_called_once()
        mock_requests_put.assert_called_with(
            url=connector.root_url, data=None, json=None, params=None, files=None, headers=headers
        )

    def test_put_json(self, mock_requests_put, faker, connector):
        json = faker.pydict()
        connector.put(json=json)

        mock_requests_put.assert_called_once()
        mock_requests_put.assert_called_with(
            url=connector.root_url, data=None, json=json, params=None, files=None, headers={}
        )

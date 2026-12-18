"""
Test module for parameters related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.params import (
    PaginationParameters,
    QEmailParameter,
    QNameParameter,
    QParameter,
    pagination_parameters,
    q_email_parameter,
    q_name_parameter,
    q_parameter,
)


def test_q_parameter(faker):
    q = faker.sentence()
    assert q_parameter(q) == q


def test_QParameter(faker):
    q = faker.sentence()
    assert QParameter(q) == q


def test_q_email_parameter(faker):
    email = faker.email()
    assert q_email_parameter(email) == email


def test_QEmailParameter(faker):
    email = faker.email()
    assert QEmailParameter(email) == email


def test_q_name_parameter(faker):
    name = faker.name()
    assert q_name_parameter(name) == name


def test_QNameParameter(faker):
    name = faker.name()
    assert QNameParameter(name) == name


def test_pagination_parameters(faker):
    page_number = faker.random_int()
    page_size = faker.random_int()

    params = pagination_parameters(page_number=page_number, page_size=page_size)
    assert "page_number" in params
    assert params["page_number"] == page_number
    assert "page_size" in params
    assert params["page_size"] == page_size


def test_PaginationParameters(faker):
    page_number = faker.random_int()
    page_size = faker.random_int()

    params = PaginationParameters(page_number=page_number, page_size=page_size)
    assert "page_number" in params
    assert params["page_number"] == page_number
    assert "page_size" in params
    assert params["page_size"] == page_size

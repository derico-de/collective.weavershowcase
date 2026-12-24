"""Pytest configuration for collective.weavershowcase tests."""
from pytest_plone import fixtures_factory

from collective.weavershowcase.testing import FUNCTIONAL_TESTING
from collective.weavershowcase.testing import INTEGRATION_TESTING


globals().update(
    fixtures_factory(
        (
            (INTEGRATION_TESTING, "integration"),
            (FUNCTIONAL_TESTING, "functional"),
        )
    )
)

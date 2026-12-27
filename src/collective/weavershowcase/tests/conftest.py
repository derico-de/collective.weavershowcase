"""Pytest configuration for collective.weavershowcase tests."""

import pytest
import transaction
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.memoize.interfaces import ICacheChooser
from plone.testing.zope import Browser
from pytest_plone import fixtures_factory
from zope.component import getUtility

from collective.weavershowcase.testing import FUNCTIONAL_TESTING
from collective.weavershowcase.testing import INTEGRATION_TESTING


globals().update(
    fixtures_factory((
        (INTEGRATION_TESTING, "integration"),
        (FUNCTIONAL_TESTING, "functional"),
    ))
)


@pytest.fixture
def portal(functional):
    return functional["portal"]


@pytest.fixture
def install(portal):
    """Return a function that makes the changes on the site, one way or the other."""

    def install(variant):
        profiles = {
            "woven": "default",
            "classic": "classic",
            "bulma": "bulma",
            "tailwind": "tailwind",
            "stock": "uninstall",
        }
        portal.portal_setup.runAllImportStepsFromProfile(
            f"profile-collective.weavershowcase:{profiles[variant]}"
        )
        transaction.commit()
        # The news and the recent portlet keep their HTML, whatever layer it is for.
        for function in ("news", "recent"):
            name = f"plone.app.portlets.portlets.{function}.render"
            getUtility(ICacheChooser)(name).ramcache.invalidateAll()

    return install


@pytest.fixture
def open_page(functional, portal):
    """Return a function that requests a page and returns its HTML."""

    def open_page(path, manager=False):
        browser = Browser(functional["app"])
        browser.raiseHttpErrors = False
        browser.addHeader("Accept", "text/html")
        if manager:
            browser.addHeader("Authorization", f"Basic {SITE_OWNER_NAME}:{SITE_OWNER_PASSWORD}")
        browser.open(f"{portal.absolute_url()}/{path}")
        return browser.contents

    return open_page

"""Test layers: a site with demo content that can switch between the variants."""

import os

import plone.weaver
from plone.app.testing import FunctionalTesting
from plone.app.testing import IntegrationTesting
from plone.app.testing import login
from plone.app.testing import PLONE_FIXTURE
from plone.app.testing import PloneSandboxLayer
from plone.app.testing import SITE_OWNER_NAME
from z3c.jbot.patches import registry as jbot_registry
from zope.publisher.interfaces.browser import IDefaultBrowserLayer

import collective.weavershowcase
import collective.weavershowcase.tests
from collective.weavershowcase.demo import create_demo_content


class ILimitsLayer(IDefaultBrowserLayer):
    """Sites with the patch of ``tests/limits.xml``."""


class ShowcaseLayer(PloneSandboxLayer):
    defaultBases = (PLONE_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        # Compile .po -> .mo so add-on translations load during tests.
        os.environ.setdefault("zope_i18n_compile_mo_files", "true")
        self.loadZCML(package=collective.weavershowcase)
        # Plone loads this file by itself, but not in tests.
        self.loadZCML("overrides.zcml", package=plone.weaver)
        self.loadZCML("limits.zcml", package=collective.weavershowcase.tests)

    def setUpPloneSite(self, portal):
        login(portal.aq_parent, SITE_OWNER_NAME)
        create_demo_content(portal)

    def tearDownZope(self, app):
        # jbot keeps the replaced templates in a module global.
        jbot_registry.clear()


FIXTURE = ShowcaseLayer()
INTEGRATION_TESTING = IntegrationTesting(bases=(FIXTURE,), name="Showcase:Integration")
FUNCTIONAL_TESTING = FunctionalTesting(bases=(FIXTURE,), name="Showcase:Functional")

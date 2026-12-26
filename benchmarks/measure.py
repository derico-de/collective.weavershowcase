"""Measure one way to change the templates, from outside: loading its ZCML, and requests.

``invoke benchmark`` runs this once per setup, each in a process of its own,
because a process keeps its template engine, its patches and its z3c.jbot overrides.
"""

import argparse
import gc
import json
import logging
from base64 import b64encode
from io import BytesIO
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import process_time

import plone.weaver
import transaction
from App.config import getConfiguration
from plone import api
from plone.app.testing import FunctionalTesting
from plone.app.testing import login
from plone.app.testing import PloneSandboxLayer
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.app.theming.interfaces import IThemeSettings
from plone.browserlayer.utils import register_layer
from zope.configuration import xmlconfig
from zope.dottedname.resolve import resolve
from ZPublisher.WSGIPublisher import publish_module

from collective.weavershowcase import bulma
from collective.weavershowcase import classic
from collective.weavershowcase import viewlets
from collective.weavershowcase import views
from collective.weavershowcase import woven
from collective.weavershowcase.demo import create_demo_content
from collective.weavershowcase.interfaces import IBulmaPatchesLayer
from collective.weavershowcase.interfaces import IClassicLayer
from collective.weavershowcase.interfaces import ICollectiveWeavershowcaseLayer


VISITOR_PAGES = {
    "Page": "garden/basil",
    "Listing": "garden/listing_view",
    "Table": "garden/tabular_view",
    "Search": "@@search?SearchableText=sow",
}
MANAGER_PAGES = {
    "Edit form": "garden/basil/edit",
    "Site setup": "@@overview-controlpanel",
    "Mail settings": "@@mail-controlpanel",
}
PAGES = VISITOR_PAGES | MANAGER_PAGES
# The packages with the ZCML of each setup, and its browser layer.
SETUPS = {
    "stock": ((), None),
    "classic": ((views, viewlets, classic), IClassicLayer),
    "woven": ((views, viewlets, woven), ICollectiveWeavershowcaseLayer),
    "many": ((views, viewlets, woven), ICollectiveWeavershowcaseLayer),
    "stock-without-theme": ((), None),
    "bulma": ((bulma,), IBulmaPatchesLayer),
}
MANY = 1000
STOCK_PACKAGES = (
    "Products.CMFPlone",
    "plone.app.content",
    "plone.app.contenttypes",
    "plone.app.layout",
    "plone.app.portlets",
    "plone.app.users",
    "plone.app.z3cform",
)
AUTHORIZATION = b64encode(f"{SITE_OWNER_NAME}:{SITE_OWNER_PASSWORD}".encode()).decode()


class BenchmarkLayer(PloneSandboxLayer):
    """A site with demo content and only the ZCML that one setup needs."""

    def __init__(self, setup):
        super().__init__(name=setup)
        self.setup = setup

    def setUpZope(self, app, configurationContext):
        packages, _browser_layer = SETUPS[self.setup]
        if woven in packages or bulma in packages:
            self.loadZCML("overrides.zcml", package=plone.weaver)
        start = process_time()
        for package in packages:
            self.loadZCML(package=package)
        self.startup_seconds = process_time() - start
        if self.setup == "many":
            load_many_patches(configurationContext)

    def setUpPloneSite(self, portal):
        login(portal.aq_parent, SITE_OWNER_NAME)
        create_demo_content(portal)
        if self.setup == "stock-without-theme":
            api.portal.set_registry_record("enabled", False, interface=IThemeSettings)


def load_many_patches(context):
    """Load patches that add no output. They take turns with the smallest templates."""
    templates = []
    for package in STOCK_PACKAGES:
        folder = Path(resolve(package).__path__[0])
        for path in folder.rglob("*.pt"):
            if "tests" not in path.parts and "<" in path.read_text():
                templates.append((path.stat().st_size, f"{package}:{path.relative_to(folder)}"))
    smallest = [name for _size, name in sorted(templates)[:100]]
    patches = [
        f'<template id="many.p{number}" inherit="{smallest[number % len(smallest)]}">'
        '<xpath expr="(//*[not(self::template-source)])[1]" position="before">'
        f'<tal:many condition="nothing">{number}</tal:many></xpath></template>'
        for number in range(MANY)
    ]
    with TemporaryDirectory() as folder:
        file = Path(folder) / "many.xml"
        file.write_text(f"<templates>{''.join(patches)}</templates>")
        xmlconfig.string(
            '<configure xmlns:plone="http://namespaces.plone.org/plone">'
            f'<plone:weave file="{file}" /></configure>',
            context=context,
        )


def start_zope(setup):
    """Set up the test layers, as a test runner does, and return the layer."""
    layer = BenchmarkLayer(setup)
    functional = FunctionalTesting(bases=(layer,), name=f"{setup}:Functional")
    layers = []

    def collect(current):
        for base in current.__bases__:
            collect(base)
        if current not in layers:
            layers.append(current)

    collect(functional)
    for current in layers:
        current.setUp()
    for current in layers:
        current.testSetUp()
    # Otherwise Zope looks for changes of a template file before it renders it.
    getConfiguration().debug_mode = False
    return layer


def request(name):
    """Publish a page and return the seconds of CPU time it takes."""
    path, _question_mark, query = PAGES[name].partition("?")
    environ = {
        "REQUEST_METHOD": "GET",
        "PATH_INFO": f"/plone/{path}",
        "QUERY_STRING": query,
        "SERVER_NAME": "nohost",
        "SERVER_PORT": "80",
        "SERVER_PROTOCOL": "HTTP/1.1",
        "HTTP_ACCEPT": "text/html",
        "wsgi.url_scheme": "http",
        "wsgi.input": BytesIO(),
        "wsgi.errors": BytesIO(),
    }
    if name in MANAGER_PAGES:
        environ["HTTP_AUTHORIZATION"] = f"Basic {AUTHORIZATION}"
    status = []
    start = process_time()
    b"".join(publish_module(environ, lambda line, headers, exc_info=None: status.append(line)))
    seconds = process_time() - start
    if status != ["200 OK"]:
        raise RuntimeError(f"{name}: {status}")
    return seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("setup", choices=SETUPS)
    parser.add_argument("--rounds", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()

    logging.disable(logging.ERROR)
    layer = start_zope(arguments.setup)
    packages, browser_layer = SETUPS[arguments.setup]
    if browser_layer:
        register_layer(browser_layer, "benchmark")
        transaction.commit()
    # The first requests compile the templates.
    first = sum(request(name) for name in PAGES)
    # Otherwise a collection of the whole heap hits one page or another at random.
    gc.collect()
    gc.freeze()
    rounds = [{name: request(name) for name in PAGES} for _round in range(arguments.rounds)]
    result = {
        "pages": {name: median(times[name] for times in rounds) * 1000 for name in PAGES},
        "startup": layer.startup_seconds,
        "first": first,
        "patches": sum(
            file.read_text().count("<template id=")
            for package in packages
            for file in Path(package.__file__).parent.glob("*.xml")
        ),
    }
    arguments.output.write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

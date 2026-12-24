"""Measure published requests with one way to change the templates.

``invoke benchmark`` runs this once per setup, each in a process of its own,
because the template engine and z3c.jbot cannot be exchanged in a running Zope.
"""

import argparse
import gc
import json
import logging
from base64 import b64encode
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import process_time

import plone.weaver
import transaction
from App.config import getConfiguration
from plone.app.testing import FunctionalTesting
from plone.app.testing import login
from plone.app.testing import PloneSandboxLayer
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.browserlayer.utils import register_layer
from plone.browserlayer.utils import unregister_layer
from plone.weaver import engine
from plone.weaver import metaconfigure
from plone.weaver.interfaces import IPatch
from plone.weaver.patch import read_weave_file
from Products.Five.browser.pagetemplatefile import getEngine
from zope.component import getGlobalSiteManager
from zope.dottedname.resolve import resolve
from ZPublisher.WSGIPublisher import publish_module

from collective.weavershowcase import bulma
from collective.weavershowcase import classic
from collective.weavershowcase import viewlets
from collective.weavershowcase import views
from collective.weavershowcase import woven
from collective.weavershowcase.demo import create_demo_content
from collective.weavershowcase.interfaces import IBulmaLayer
from collective.weavershowcase.interfaces import IBulmaPatchesLayer
from collective.weavershowcase.interfaces import IBulmaTransformLayer
from collective.weavershowcase.interfaces import IClassicLayer
from collective.weavershowcase.interfaces import ICollectiveWeavershowcaseLayer
from collective.weavershowcase.tests.test_bulma import bootstrap_classes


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
MANY = (100, 500, 1000)
CROWD = 100
CHECKED = 100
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
        if self.setup == "stock":
            return
        if self.setup == "bulma":
            self.loadZCML("overrides.zcml", package=plone.weaver)
            start = process_time()
            self.loadZCML(package=bulma)
            self.startup_seconds = process_time() - start
            return
        self.loadZCML(package=views)
        self.loadZCML(package=viewlets)
        if self.setup == "classic":
            self.loadZCML(package=classic)
            return
        self.loadZCML("overrides.zcml", package=plone.weaver)
        self.checks = [0, 0]
        with (
            timed(metaconfigure, "check_patch", self.checks),
            timed(metaconfigure, "warn_about_conflicts", self.checks),
        ):
            self.loadZCML(package=woven)

    def setUpPloneSite(self, portal):
        login(portal.aq_parent, SITE_OWNER_NAME)
        create_demo_content(portal)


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
    return layer, functional


def request(name):
    """Publish a page and return the seconds of CPU time it takes."""
    return publish(name)[0]


def publish(name):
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
    page = b"".join(
        publish_module(environ, lambda line, headers, exc_info=None: status.append(line))
    )
    seconds = process_time() - start
    if status != ["200 OK"]:
        raise RuntimeError(f"{name}: {status}")
    return seconds, page


def measure(variants, rounds):
    """Return the median milliseconds per page for each variant.

    The variants take turns, so what slows down the computer hits all of them.
    """
    seconds = {variant: {name: [] for name in PAGES} for variant in variants}
    for current in range(rounds + 1):
        for variant, activate in variants.items():
            with activate():
                for name in PAGES:
                    elapsed = request(name)
                    # The first round fills the caches.
                    if current:
                        seconds[variant][name].append(elapsed)
        if not current:
            # Otherwise a collection of the whole heap hits one page or another at random.
            gc.collect()
            gc.freeze()
    return {
        variant: {name: round(median(values) * 1000, 2) for name, values in pages.items()}
        for variant, pages in seconds.items()
    }


@contextmanager
def registered(patches):
    """Register nothing but these patches."""
    registry = getGlobalSiteManager()
    before = dict(registry.getUtilitiesFor(IPatch))
    for name in before:
        registry.unregisterUtility(provided=IPatch, name=name)
    for patch in patches:
        registry.registerUtility(patch, IPatch, name=patch.id)
    try:
        yield
    finally:
        for patch in patches:
            registry.unregisterUtility(provided=IPatch, name=patch.id)
        for name, patch in before.items():
            registry.registerUtility(patch, IPatch, name=name)


def stock_templates():
    templates = []
    for package in STOCK_PACKAGES:
        folder = Path(resolve(package).__path__[0])
        for path in sorted(folder.rglob("*.pt")):
            if "tests" not in path.parts and "<" in path.read_text():
                templates.append(f"{package}:{path.relative_to(folder)}")
    return templates


def many_patches(count, templates):
    """Return patches that take turns with the templates and add no output."""
    records = [
        f'<template id="many.p{number}" inherit="{templates[number % len(templates)]}">'
        '<xpath expr="(//*[not(self::template-source)])[1]" position="before">'
        f'<tal:many condition="nothing">{number}</tal:many></xpath></template>'
        for number in range(count)
    ]
    with TemporaryDirectory() as folder:
        file = Path(folder) / "many.xml"
        file.write_text(f"<templates>{''.join(records)}</templates>")
        return read_weave_file(str(file), resolve, metaconfigure.resolve_template)


@contextmanager
def timed(owner, name, totals):
    """Count the calls of a function and add up the time they take."""
    original = owner.__dict__[name] if isinstance(owner, type) else getattr(owner, name)
    function = getattr(original, "__func__", original)

    def wrapper(*args, **kwargs):
        start = process_time()
        try:
            return function(*args, **kwargs)
        finally:
            totals[0] += 1
            totals[1] += process_time() - start

    setattr(owner, name, classmethod(wrapper) if isinstance(original, classmethod) else wrapper)
    try:
        yield
    finally:
        setattr(owner, name, original)


def engine_work():
    """Return per page how often the engine looks for patches and weaves, once all is warm."""
    work = {}
    for name in PAGES:
        request(name)
        lookups, weaves = [0, 0], [0, 0]
        with (
            timed(engine, "active_patches", lookups),
            timed(engine, "cook_woven", weaves),
        ):
            request(name)
        work[name] = {
            "lookups": lookups[0],
            "lookup_ms": round(lookups[1] * 1000, 2),
            "weaves": weaves[0],
            "weave_ms": round(weaves[1] * 1000, 2),
        }
    return work


def first_use(patches):
    """Measure how long it takes to weave and compile each patched template once."""
    names = {(patch.template,) for patch in patches}
    start = process_time()
    for name in names:
        text = Path(engine.template_file(name[0])).read_text()
        engine.cook_woven(name[0], text, engine.all_patches(name), getEngine(), "text/html")
    return {"templates": len(names), "ms": round((process_time() - start) * 1000, 1)}


def check_seconds(patches):
    """Return the seconds that Plone takes at startup to check these patches."""
    start = process_time()
    for patch in patches:
        metaconfigure.check_patch(patch)
    return process_time() - start


def measure_woven(layer, rounds):
    ours = [patch for _name, patch in getGlobalSiteManager().getUtilitiesFor(IPatch)]
    extra = many_patches(max(MANY), stock_templates())
    crowd = many_patches(CROWD, ["Products.CMFPlone:main_template"])
    variants = {"no patches": lambda: registered([])}
    variants["showcase"] = lambda: registered(ours)
    for count in MANY:
        variants[f"showcase and {count} more"] = lambda count=count: registered([
            *ours,
            *extra[:count],
        ])
    result = {
        "pages": measure(variants, rounds),
        "patches": len(ours),
        "startup_ms": round(layer.checks[1] * 1000),
        "first_use": first_use(ours),
        "work": {},
    }
    with registered(extra[:CHECKED]):
        result["more_checks"] = {
            "patches": CHECKED,
            "ms": round(check_seconds(extra[:CHECKED]) * 1000),
        }
    with registered(crowd):
        result["crowd"] = {"patches": CROWD, **first_use(crowd)}
    for variant, activate in variants.items():
        with activate():
            result["work"][variant] = engine_work()
    return result


@contextmanager
def site_with(layer):
    """Activate a browser layer, and warm up the site after the change."""
    if layer:
        register_layer(layer, "benchmark")
        transaction.commit()
    request("Page")
    request("Mail settings")
    try:
        yield
    finally:
        if layer:
            unregister_layer("benchmark")
            transaction.commit()


def measure_bulma(layer, rounds):
    ours = [patch for _name, patch in getGlobalSiteManager().getUtilitiesFor(IPatch)]
    variants = {
        "Stock Plone": lambda: site_with(None),
        "Bulma, classes of Bootstrap": lambda: site_with(IBulmaLayer),
        "Renamed by patches": lambda: site_with(IBulmaPatchesLayer),
        "Renamed in the finished page": lambda: site_with(IBulmaTransformLayer),
    }
    result = {
        "pages": measure(variants, rounds),
        "patches": len(ours),
        "startup_ms": round(layer.startup_seconds * 1000),
        "first_use": first_use(ours),
        "left": {},
    }
    for variant, activate in variants.items():
        with activate():
            result["left"][variant] = {
                name: bootstrap_classes(publish(name)[1].decode()).total() for name in PAGES
            }
    with site_with(IBulmaPatchesLayer):
        result["work"] = engine_work()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("setup", choices=("stock", "classic", "woven", "bulma"))
    parser.add_argument("--rounds", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()

    logging.disable(logging.ERROR)
    layer, _functional = start_zope(arguments.setup)
    addon_layer = {"classic": IClassicLayer, "woven": ICollectiveWeavershowcaseLayer}
    if arguments.setup in addon_layer:
        register_layer(addon_layer[arguments.setup], "collective.weavershowcase")
        transaction.commit()
    if arguments.setup == "woven":
        result = measure_woven(layer, arguments.rounds)
    elif arguments.setup == "bulma":
        result = measure_bulma(layer, arguments.rounds)
    else:

        @contextmanager
        def as_it_is():
            yield

        result = {"pages": measure({arguments.setup: as_it_is}, arguments.rounds)}
    arguments.output.write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

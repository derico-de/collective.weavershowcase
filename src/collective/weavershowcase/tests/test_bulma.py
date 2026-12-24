"""Stock Plone with the classes of Bulma, renamed by patches or in the finished page."""

import re
from collections import Counter
from pathlib import Path

import pytest
import transaction
from lxml import html
from plone.app.textfield.value import RichTextValue
from plone.browserlayer.utils import register_layer
from plone.weaver import engine
from plone.weaver.interfaces import IPatch
from plone.weaver.metaconfigure import check_patch
from zope.component import getGlobalSiteManager

from collective.weavershowcase import bulma
from collective.weavershowcase.bulma.classes import BULMA
from collective.weavershowcase.bulma.classes import ClassMap
from collective.weavershowcase.bulma.classes import RenameClasses
from collective.weavershowcase.interfaces import IBulmaTransformLayer


STYLESHEET = Path(bulma.__file__).parent / "static/bulma.min.css"
OUTSIDE_THE_TOOLBAR = "//*[@class][not(ancestor-or-self::*[@id='edit-zone'])]"
PLONE_CLASSES = {"documentFirstHeading"}
# Plone sets these in Python, in a place that no template prints on its own.
OUT_OF_REACH = {"input.form-check-input", "select.form-select", "textarea.form-control"}


def bootstrap_classes(page):
    """Count the classes that the map would still rename."""
    left = Counter()
    for element in html.fromstring(page).xpath(OUTSIDE_THE_TOOLBAR):
        for name in element.get("class").split():
            if name not in BULMA.new_names(name, element.tag):
                left[f"{element.tag}.{name}"] += 1
    return left


def test_the_map_leads_to_classes_that_bulma_has():
    known = set(re.findall(r"\.(-?[a-zA-Z][\w-]*)", STYLESHEET.read_text())) | PLONE_CLASSES
    assert {new for names in BULMA.names.values() for new in names} - known == set()


@pytest.mark.parametrize(
    ("template", "renamed"),
    [
        ('<a class="btn btn-primary x">', '<a class="button is-primary x">'),
        ('<input class="form-control" />', '<input class="input" />'),
        ('<textarea class="form-control">', '<textarea class="textarea">'),
        ('<li class="nav-item">', '<li class="">'),
        ("<p class='btn ${view/btn} btn-${kind}'>", "<p class='button ${view/btn} btn-${kind}'>"),
        (
            "<a class=\"btn ${python:'active' if btn else ''}\">",
            "<a class=\"button ${python:'is-active' if btn else ''}\">",
        ),
        (
            "<p tal:attributes=\"id btn; class python:x and 'btn y' or 'btn'; title btn\">",
            "<p tal:attributes=\"id btn; class python:x and 'button y' or 'button'; title btn\">",
        ),
        (
            '<p tal:attributes="class string:btn $btn;">',
            '<p tal:attributes="class string:button $btn;">',
        ),
        ('<p title="btn" id="btn">btn</p>', '<p title="btn" id="btn">btn</p>'),
    ],
)
def test_classes_are_renamed_where_a_template_writes_them(template, renamed):
    class_map = ClassMap(
        "btn = button\nbtn-primary = is-primary\nactive = is-active\n"
        "form-control = input\ntextarea.form-control = textarea\nnav-item =\n"
    )
    assert RenameClasses(class_map).apply(template, "my.patch") == renamed


def test_every_renamed_template_compiles(functional):
    patches = [
        patch
        for name, patch in getGlobalSiteManager().getUtilitiesFor(IPatch)
        if name.startswith("weavershowcase.bulma.classes.")
    ]
    assert len(patches) > 100
    for patch in patches:
        check_patch(patch)


@pytest.mark.parametrize(
    ("path", "manager", "out_of_reach"),
    [
        ("", False, set()),
        ("garden/basil", False, set()),
        ("garden/listing_view?b_start:int=20", False, set()),
        ("garden/tabular_view", False, set()),
        ("garden/photos/album_view", False, set()),
        ("@@search?SearchableText=sow", False, set()),
        ("login", False, set()),
        ("garden/basil/edit", True, OUT_OF_REACH),
        ("@@mail-controlpanel", True, set()),
    ],
)
def test_pages_have_the_classes_of_bulma(portal, install, open_page, path, manager, out_of_reach):
    assert bootstrap_classes(open_page(path, manager))
    install("bulma")
    page = open_page(path, manager)
    assert set(bootstrap_classes(page)) == out_of_reach
    stylesheets = " ".join(html.fromstring(page).xpath("//link[@rel='stylesheet']/@href"))
    assert "bulma.min.css" in stylesheets
    assert "barceloneta.min.css" not in stylesheets
    assert "error while rendering" not in page


def test_the_toolbar_keeps_bootstrap(install, open_page):
    toolbars = []
    for variant in ("stock", "bulma"):
        install(variant)
        page = html.fromstring(open_page("garden/basil", manager=True))
        toolbars.append(page.xpath("//*[@id='edit-zone']//@class"))
    assert toolbars[0] == toolbars[1]
    assert any("nav-link" in classes for classes in toolbars[0])


@pytest.mark.parametrize(
    ("path", "manager", "selector"),
    [
        ("garden/basil", False, "nav#portal-breadcrumbs.breadcrumb"),
        ("garden/basil", False, "nav.breadcrumb li.is-active > a"),
        ("garden/basil", False, "ul#portal-globalnav.pat-navigationmarker"),
        ("garden/basil", False, "h1.title"),
        ("garden/basil", False, "#parent-fieldname-text.content"),
        ("garden/basil", False, "#portal-globalnav > li.has-dropdown > a.navbar-link"),
        ("garden/basil", False, "#portal-globalnav ul.navbar-dropdown > li > a.navbar-item"),
        ("garden/listing_view", False, "nav.pagination span.pagination-link.is-current"),
        ("garden/basil/edit", True, "input#form-widgets-IDublinCore-title.input"),
        ("garden/basil/edit", True, "button.button.is-primary"),
        ("@@mail-controlpanel", True, "div.tabs > ul > li.is-active > a[data-bs-toggle]"),
        ("@@site-controlpanel", True, "div.select > select"),
    ],
)
def test_structure_that_bulma_needs(portal, install, open_page, path, manager, selector):
    portal.portal_registry["plone.generate_tabs"] = True
    portal.portal_registry["plone.navigation_depth"] = 2
    # The catalog of the test site does not know which items are excluded.
    portal.portal_registry["plone.show_excluded_items"] = True
    install("bulma")
    assert html.fromstring(open_page(path, manager)).cssselect(selector)


@pytest.mark.parametrize(
    ("path", "manager"), [("garden/basil", False), ("garden/basil/edit", True)]
)
def test_the_transform_reaches_every_class(open_page, path, manager):
    assert bootstrap_classes(open_page(path, manager))
    register_layer(IBulmaTransformLayer, "collective.weavershowcase.bulma")
    transaction.commit()
    page = open_page(path, manager)
    assert "error while rendering" not in page
    assert bootstrap_classes(page) == {}


def test_the_transform_also_changes_what_editors_write_but_a_patch_does_not(
    portal, install, open_page
):
    text = RichTextValue('<table class="table table-striped"></table>', "text/html", "text/html")
    portal.garden.basil.text = text
    install("bulma")
    assert 'class="table table-striped"' in open_page("garden/basil")
    install("stock")
    register_layer(IBulmaTransformLayer, "collective.weavershowcase.bulma")
    transaction.commit()
    assert 'class="table is-fullwidth is-striped"' in open_page("garden/basil")


@pytest.mark.parametrize("path", ["@@overview-controlpanel", "@@mail-controlpanel"])
def test_control_panels_are_woven_once(install, open_page, monkeypatch, path):
    install("bulma")
    open_page(path, manager=True)
    woven = []
    weave = engine.weave
    monkeypatch.setattr(
        engine, "weave", lambda text, patches: woven.append(patches) or weave(text, patches)
    )
    open_page(path, manager=True)
    assert woven == []

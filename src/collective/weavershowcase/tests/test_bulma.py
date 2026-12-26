"""Stock Plone with the classes of Bulma, added by patches."""

import re
from pathlib import Path

import pytest
from lxml import etree
from lxml import html
from plone.app.textfield.value import RichTextValue
from plone.weaver import engine

from collective.weavershowcase import bulma


FOLDER = Path(bulma.__file__).parent
# These are for the JavaScript of Plone.
PLONE_CLASSES = {"pat-navigationmarker", "portalMessage"}


def test_the_patches_add_classes_that_bulma_has():
    added = set()
    for file in FOLDER.glob("*.xml"):
        for attribute in etree.parse(file).iterfind(".//attribute[@name='class']"):
            classes = attribute.get("add") or attribute.text or ""
            added.update(re.sub(r"\$\{.*\}", "", classes).split())
    stylesheet = (FOLDER / "static/bulma.min.css").read_text()
    known = set(re.findall(r"\.(-?[a-zA-Z][\w-]*)", stylesheet))
    assert added
    assert added - known - PLONE_CLASSES == set()


def test_the_stylesheet_of_bulma_takes_the_place_of_the_theme(install, open_page):
    install("bulma")
    page = html.fromstring(open_page("garden/basil"))
    stylesheets = " ".join(page.xpath("//link[@rel='stylesheet']/@href"))
    assert "bulma.min.css" in stylesheets
    assert "barceloneta.min.css" not in stylesheets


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
        ("garden/basil", False, "#section-category a.button.is-primary"),
        ("garden/basil", False, ".portletNavigationTree nav.card-content"),
        ("garden/listing_view", False, "article.columns > .column"),
        ("garden/listing_view", False, "nav.pagination span.pagination-link.is-current"),
        ("garden/summary_view", False, "article.columns > .column"),
        ("garden/tabular_view", False, ".table-container > table.table.is-striped"),
        ("garden/photos/album_view", False, ".columns > .column .card-content > .title"),
        ("@@search?SearchableText=sow", False, ".has-addons > input.input"),
        ("@@search?SearchableText=sow", False, "ol.panel > li.panel-block"),
        ("@@search?SearchableText=nothing", False, ".notification.is-info"),
        ("login", False, ".card-content input[type=password].input"),
        ("garden/basil/edit", True, "input#form-widgets-IDublinCore-title.input"),
        ("garden/basil/edit", True, "button.button.is-primary"),
        ("garden/basil/edit", True, "textarea#form-widgets-IDublinCore-description.textarea"),
        ("garden/basil/edit", True, "label.label"),
        ("garden/basil/edit", True, ".portletRecent .card-header-title"),
        ("garden/basil/edit?form.buttons.cancel=1", True, ".portalMessage.notification.is-info"),
        ("@@overview-controlpanel", True, "ul.configlets.columns > li.column"),
        ("@@site-controlpanel", True, "header > h1.title + p.subtitle"),
        ("@@mail-controlpanel", True, "div.tabs > ul > li.is-active > a[data-bs-toggle]"),
        ("@@site-controlpanel", True, "div.select > select"),
    ],
)
def test_pages_have_the_markup_of_bulma(portal, install, open_page, path, manager, selector):
    portal.portal_registry["plone.generate_tabs"] = True
    portal.portal_registry["plone.navigation_depth"] = 2
    # The catalog of the test site does not know which items are excluded.
    portal.portal_registry["plone.show_excluded_items"] = True
    install("bulma")
    page = open_page(path, manager)
    assert html.fromstring(page).cssselect(selector)
    assert "error while rendering" not in page


def test_a_patch_does_not_change_what_editors_write(portal, install, open_page):
    text = RichTextValue('<table class="table table-striped"></table>', "text/html", "text/html")
    portal.garden.basil.text = text
    install("bulma")
    assert 'class="table table-striped"' in open_page("garden/basil")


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

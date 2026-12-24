"""Patches and the classic mechanisms make the same changes."""

import re

import pytest
from lxml import html


VISITOR = [
    "",
    "garden/basil",
    "garden/listing_view",
    "garden/listing_view?b_start:int=20",
    "garden/summary_view",
    "garden/tabular_view",
    "garden/full_view",
    "garden/cards_view",
    "garden/photos/album_view",
    "garden-news/seed-swap",
    "@@search?SearchableText=sow",
    "login",
    "no-such-page",
]
MANAGER = [
    "garden/basil",
    "garden/listing_view",
    "garden/basil/edit",
    "garden/++add++Document",
    "@@overview-controlpanel",
    "@@site-controlpanel",
    "@@mail-controlpanel",
    "@@usergroup-userprefs",
    "prefs_install_products_form",
]


def lines(page):
    """Return the tags and texts of a page, without what always differs.

    These are the CSRF tokens, and the body class with the file name of the
    template, see ``test_an_override_changes_the_body_class``.
    """
    page = re.sub(r"\b[0-9a-f]{40}\b", "token", page)
    root = html.fromstring(re.sub(r"\btemplate-[\w-]+", "template", page))
    found = []
    for element in root.iter():
        if isinstance(element.tag, str):
            attributes = sorted((name, " ".join(value.split())) for name, value in element.items())
            found.append(f"<{element.tag} {attributes}>")
        found.extend(" ".join(text.split()) for text in (element.text, element.tail) if text)
    return [line for line in found if line]


@pytest.mark.parametrize(
    ("path", "manager"),
    [(path, False) for path in VISITOR] + [(path, True) for path in MANAGER],
)
def test_same_page(install, open_page, path, manager):
    pages = {}
    for variant in ("stock", "woven", "classic"):
        install(variant)
        pages[variant] = lines(open_page(path, manager))
    assert pages["woven"] == pages["classic"]
    assert pages["woven"] != pages["stock"]
    assert not any("error while rendering" in line for line in pages["woven"])

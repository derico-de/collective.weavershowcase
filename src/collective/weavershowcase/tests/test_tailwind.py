"""Stock Plone with utility classes of Tailwind CSS, added by patches."""

import re
from pathlib import Path

import pytest
from lxml import etree
from lxml import html

from collective.weavershowcase import tailwind


FOLDER = Path(tailwind.__file__).parent


def test_the_stylesheet_has_the_classes_of_the_patches():
    attributes = etree.parse(FOLDER / "weave.xml").iterfind(".//attribute[@name='class']")
    added = {name for attribute in attributes for name in attribute.get("add").split()}
    stylesheet = (FOLDER / "static/tailwind.min.css").read_text()
    selectors = re.findall(r"\.(tw(?:\\.|[\w-])+)", stylesheet)
    assert added
    assert added == {re.sub(r"\\(.)", r"\1", selector) for selector in selectors}


def test_the_stylesheet_comes_after_bootstrap(install, open_page):
    install("tailwind")
    page = html.fromstring(open_page("garden/basil"))
    stylesheets = page.xpath("//link[@rel='stylesheet']/@href")
    assert any("barceloneta" in href for href in stylesheets)
    assert "tailwind.min.css" in stylesheets[-1]


@pytest.mark.parametrize(
    ("path", "selector"),
    [
        ("garden/basil", r"h1.tw\:md\:text-6xl"),
        ("garden/basil", r"#section-category a.btn.tw\:rounded-full"),
        ("garden/listing_view", r".entries > article.row.tw\:hover\:shadow-lg"),
    ],
)
def test_pages_have_the_classes_next_to_those_of_bootstrap(install, open_page, path, selector):
    install("tailwind")
    page = open_page(path)
    assert html.fromstring(page).cssselect(selector)
    assert "error while rendering" not in page

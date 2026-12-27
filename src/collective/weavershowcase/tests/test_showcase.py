"""The overview page, the viewlet, the helpers and the profiles."""

import re

import pytest
from DateTime import DateTime
from plone.app.textfield.value import RichTextValue
from plone.browserlayer.utils import registered_layers

from collective.weavershowcase.cases import CASES
from collective.weavershowcase.cases import MARKUP_VIEWLET
from collective.weavershowcase.cases import PATCH
from collective.weavershowcase.cases import WEAVE_SOURCE
from collective.weavershowcase.interfaces import IBulmaPatchesLayer
from collective.weavershowcase.interfaces import IClassicLayer
from collective.weavershowcase.interfaces import ICollectiveWeavershowcaseLayer
from collective.weavershowcase.interfaces import ITailwindLayer
from collective.weavershowcase.views.showcase_helpers import ShowcaseHelpers


class TestCases:
    def test_every_patch_is_listed(self):
        patches = set(re.findall(r'<template id="([^"]+)"', WEAVE_SOURCE))
        assert {case.patch_id for case in CASES if case.patch_id} == patches

    @pytest.mark.parametrize("case", CASES, ids=lambda case: case.title)
    def test_a_recommended_patch_is_shorter_than_the_copy(self, case):
        if case.verdict is PATCH and case.replaces != MARKUP_VIEWLET:
            assert case.patch_lines < case.classic_lines


class TestOverview:
    @pytest.mark.parametrize("variant", ["woven", "classic"])
    def test_lists_all_changes(self, install, open_page, variant):
        install(variant)
        page = open_page("@@weaver-showcase")
        table = page.split('id="showcase-cases"')[1].split("</table>")[0]
        assert table.count("<tr>") == len(CASES) + 1

    @pytest.mark.parametrize("variant", ["woven", "classic"])
    def test_fills_the_new_slot(self, install, open_page, variant):
        install(variant)
        page = open_page("@@weaver-showcase")
        assert page.index('id="showcase-hero"') < page.index('id="content"')

    def test_is_gone_without_the_addon(self, install, open_page):
        install("stock")
        assert "showcase-cases" not in open_page("@@weaver-showcase")


@pytest.mark.parametrize(
    ("variant", "layer"),
    [
        ("woven", ICollectiveWeavershowcaseLayer),
        ("classic", IClassicLayer),
        ("bulma", IBulmaPatchesLayer),
        ("tailwind", ITailwindLayer),
        ("stock", None),
    ],
)
def test_profiles_leave_one_layer(install, variant, layer):
    ours = {ICollectiveWeavershowcaseLayer, IClassicLayer, IBulmaPatchesLayer, ITailwindLayer}
    for previous in ("woven", "classic", "bulma", "tailwind"):
        install(previous)
        install(variant)
        assert ours & set(registered_layers()) == ({layer} if layer else set())


@pytest.mark.parametrize(
    ("version", "variant", "layer"),
    [
        ("1000", "classic", IClassicLayer),
        ("1001", "bulma", IBulmaPatchesLayer),
        ("1002", "tailwind", ITailwindLayer),
    ],
)
def test_upgrade_removes_the_layer(portal, install, version, variant, layer):
    install(variant)
    portal.portal_setup.setLastVersionForProfile("collective.weavershowcase:default", version)
    portal.portal_setup.upgradeProfile("collective.weavershowcase:default")
    assert layer not in registered_layers()
    assert ICollectiveWeavershowcaseLayer in registered_layers()


class TestRelatedViewlet:
    def test_lists_pages_with_the_same_tag(self, install, open_page):
        install("woven")
        related = open_page("garden/basil").split('id="showcase-related"')[1].split("</section>")[0]
        assert related.count("<li") == 5
        assert "garden/basil" not in related

    def test_is_for_pages_only(self, install, open_page):
        install("woven")
        assert "showcase-related" not in open_page("garden")


class TestHelpers:
    @pytest.mark.parametrize(("words", "minutes"), [(0, 0), (1, 1), (200, 1), (201, 2)])
    def test_reading_minutes(self, integration, words, minutes):
        page = integration["portal"].garden.basil
        page.text = RichTextValue(f"<p>{'sow ' * words}</p>", "text/html", "text/html")
        assert ShowcaseHelpers(page, integration["request"]).reading_minutes() == minutes

    def test_reading_minutes_without_a_text(self, integration):
        folder = integration["portal"].garden
        assert ShowcaseHelpers(folder, integration["request"]).reading_minutes() == 0

    @pytest.mark.parametrize(("age", "is_new"), [(0, True), (6, True), (8, False)])
    def test_is_new(self, age, is_new):
        assert ShowcaseHelpers(None, None).is_new((DateTime() - age).ISO()) is is_new

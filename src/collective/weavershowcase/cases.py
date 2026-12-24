"""The changes of the showcase, and what each one replaces."""

import re
from dataclasses import dataclass
from pathlib import Path

from plone.weaver.interfaces import IPatch
from zope.component import getUtility

from collective.weavershowcase.i18n import _


HERE = Path(__file__).parent

OVERRIDE = _("Template override (z3c.jbot)")
MARKUP_VIEWLET = _("Viewlet without logic")
LOGIC_VIEWLET = _("Viewlet with logic")
RENDERER = _("Portlet renderer")
SLOTS = _("Macros and slots")
VIEW = _("View of its own")

PATCH = _("Patch")
EITHER = _("Either")
KEEP = _("Keep the classic way")


@dataclass(frozen=True)
class Case:
    """One change, made by a patch and by the classic file in ``classic/``."""

    title: str
    patch_id: str
    see: str
    replaces: str = OVERRIDE
    verdict: str = PATCH
    classic_file: str = ""

    @property
    def template(self):
        if not self.patch_id:
            return ""
        return self._patch.override_name or self._patch.template

    @property
    def _patch(self):
        return getUtility(IPatch, name=self.patch_id)

    @property
    def patch_lines(self):
        if not self.patch_id:
            return 0
        source = Path(self._patch.file).read_text()
        start = source.index(f'<template id="{self.patch_id}"')
        return len(re.split(r"\n", source[start : source.index("</template>", start)]))

    @property
    def classic_lines(self):
        path = self.classic_file or f"classic/overrides/{self._patch.override_name}"
        return len((HERE / path).read_text().splitlines())


CASES = (
    Case(
        _("Notice in the page header"),
        "weavershowcase.notice",
        "",
        MARKUP_VIEWLET,
        EITHER,
        "classic/notice.pt",
    ),
    Case(
        _("Link back to the top"),
        "weavershowcase.top-link",
        "",
        MARKUP_VIEWLET,
        PATCH,
        "classic/toplink.pt",
    ),
    Case(_("New slot for a banner"), "weavershowcase.hero-slot", "@@weaver-showcase"),
    Case(_("Site name next to the logo"), "weavershowcase.logo", ""),
    Case(_("Visible link to the advanced search"), "weavershowcase.advanced-search", ""),
    Case(
        _("Breadcrumbs with schema.org data"),
        "weavershowcase.breadcrumbs",
        "garden/basil",
        verdict=EITHER,
    ),
    Case(_("Reading time in the byline"), "weavershowcase.reading-time", "garden/basil"),
    Case(_("Visible heading above the tags"), "weavershowcase.tags-heading", "garden/basil"),
    Case(
        _("Pages with the same tags"),
        "",
        "garden/basil",
        LOGIC_VIEWLET,
        KEEP,
        "viewlets/related.pt",
    ),
    Case(
        _("Count, tags and a badge for new items"),
        "weavershowcase.listing",
        "garden/listing_view",
    ),
    Case(_("Described “Read more” links"), "weavershowcase.summary", "garden/summary_view"),
    Case(_("Column with the tags"), "weavershowcase.tabular", "garden/tabular_view"),
    Case(_("Date below each picture"), "weavershowcase.album", "garden/photos/album_view"),
    Case(_("Page number below a batch"), "weavershowcase.batch", "garden/listing_view"),
    Case(
        _("Listing with cards"),
        "weavershowcase.cards",
        "garden/cards_view",
        SLOTS,
        EITHER,
        "classic/cards.pt",
    ),
    Case(
        _("Description in the news portlet"),
        "weavershowcase.news-portlet",
        "",
        RENDERER,
        PATCH,
        "classic/portlets/news.pt",
    ),
    Case(
        _("Badge in the portlet with recent changes"),
        "weavershowcase.recent-portlet",
        "",
        RENDERER,
        PATCH,
        "classic/portlets/recent.pt",
    ),
    Case(
        _("Number of children in the navigation portlet"),
        "weavershowcase.navigation-portlet",
        "garden",
    ),
    Case(
        _("Jump links in the site setup"),
        "weavershowcase.site-setup",
        "@@overview-controlpanel",
    ),
    Case(
        _("Tab for the add-ons in every control panel"),
        "weavershowcase.addons-tab",
        "@@site-controlpanel",
        VIEW,
        PATCH,
        "classic/prefsmaintemplate.pt",
    ),
    Case(
        _("Link from a control panel to its registry records"),
        "weavershowcase.registry-link",
        "@@mail-controlpanel",
    ),
    Case(
        _("E-mail addresses in the user list"),
        "weavershowcase.users",
        "@@usergroup-userprefs",
    ),
    Case(
        _("Jump links in the add-ons control panel"),
        "weavershowcase.addons",
        "prefs_install_products_form",
    ),
    Case(_("The word “required” in every form"), "weavershowcase.required", "garden/basil/edit"),
    Case(_("Note above the login form"), "weavershowcase.login", "login"),
    Case(
        _("Content type in the search results"),
        "weavershowcase.search",
        "@@search?SearchableText=sow",
    ),
    Case(_("Search form on the 404 page"), "weavershowcase.not-found", "no-such-page"),
)

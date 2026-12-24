"""Where a patch does nothing, or not the same as a viewlet or an override."""

import re
from pathlib import Path

import pytest
from plone.app.viewletmanager.interfaces import IViewletSettingsStorage
from plone.weaver.interfaces import IPatch
from plone.weaver.interfaces import WeaveError
from plone.weaver.metaconfigure import resolve_template
from plone.weaver.patch import Operation
from plone.weaver.patch import read_weave_file
from Products.PageTemplates.ZopePageTemplate import ZopePageTemplate
from zope.component import getGlobalSiteManager
from zope.component import getSiteManager
from zope.component import getUtility
from zope.dottedname.resolve import resolve
from zope.i18n.simpletranslationdomain import SimpleTranslationDomain


NEW_BADGE = '<span class="badge bg-success">New</span>'


def template_class(page):
    return re.search(r'<body[^>]*class="[^"]*\btemplate-([\w-]+)', page).group(1)


def test_a_patch_to_the_default_of_a_slot_is_gone_where_a_view_fills_the_slot(install, open_page):
    install("woven")
    assert NEW_BADGE in open_page("garden/listing_view").split('id="content-core"')[1]
    summary = open_page("garden/summary_view").split('id="content-core"')[1]
    assert NEW_BADGE not in summary.split('id="portal-column-two"')[0]


@pytest.mark.parametrize("view", ["listing_view", "summary_view", "cards_view"])
def test_a_patch_in_a_macro_reaches_every_view_that_uses_it(install, open_page, view):
    install("woven")
    assert 'class="showcase-count' in open_page(f"garden/{view}")


def test_modal_dialogs_have_a_main_template_of_their_own(install, open_page):
    install("woven")
    assert "showcase-notice" in open_page("garden/basil")
    assert "showcase-notice" not in open_page("garden/basil?ajax_load=1")


def test_the_main_navigation_is_not_in_a_template(install, open_page):
    install("woven")
    template, _override = resolve_template("plone.app.layout:viewlets/sections.pt")
    assert "<li" not in Path(template).read_text()
    navigation = open_page("").split('id="portal-globalnav"')[1].split("</ul>")[0]
    assert "<li" in navigation


def test_a_template_made_through_the_web_can_not_be_named(portal):
    portal.portal_view_customizations._setObject("hello", ZopePageTemplate("hello", "<p>Hello</p>"))
    with pytest.raises(WeaveError, match="there is no such template"):
        resolve_template("Products.CMFPlone:portal_view_customizations/hello")


@pytest.mark.parametrize("own_content", ["tal:content='string:mine'", "tal:replace='string:mine'"])
def test_content_added_inside_an_element_with_tal_content_is_lost(portal, own_content):
    template = f"<div><p {own_content}>old</p></div>"
    patched = Operation("//p", "inside", payload="<b>added</b>").apply(template, "my.patch")
    assert "<b>added</b>" in patched
    html = ZopePageTemplate("page", patched).__of__(portal)()
    assert "mine" in html
    assert "added" not in html


def test_content_added_inside_a_translated_element_is_lost_in_the_translation(portal):
    template = "<a i18n:domain='garden' i18n:translate='read_more'>Read more</a>"
    patched = Operation("//a", "inside", payload="<b>added</b>").apply(template, "my.patch")
    page = ZopePageTemplate("page", patched).__of__(portal)
    assert page() == "<a>Read more<b>added</b></a>"
    domain = SimpleTranslationDomain("garden", {("en", "read_more"): "Keep reading"})
    getSiteManager().registerUtility(domain, name="garden")
    assert page() == "<a>Keep reading</a>"


def test_a_patch_can_add_a_viewlet_manager_to_a_new_place(install, open_page, tmp_path):
    file = tmp_path / "weave.xml"
    file.write_text("""
<templates>
  <template id="my.place" inherit="Products.CMFPlone:main_template">
    <xpath expr="//div[@id='portal-header']" position="inside">
      <div id="my-place" tal:content="structure provider:plone.belowcontentbody" />
    </xpath>
  </template>
</templates>
""")
    install("woven")
    before = open_page("garden/basil").count('id="showcase-related"')
    for patch in read_weave_file(str(file), resolve, resolve_template):
        getGlobalSiteManager().registerUtility(patch, IPatch, name=patch.id)
    try:
        page = open_page("garden/basil")
    finally:
        getGlobalSiteManager().unregisterUtility(provided=IPatch, name="my.place")
    assert page.count('id="showcase-related"') == before + 1
    assert 'id="showcase-related"' in page.split('id="my-place"')[1].split("<main")[0]


def test_site_managers_can_hide_a_viewlet_but_not_a_patch(portal, install, open_page):
    storage = getUtility(IViewletSettingsStorage)
    storage.setHidden(
        "plone.portalheader", portal.getCurrentSkinName(), ("collective.weavershowcase.notice",)
    )
    install("classic")
    assert "showcase-notice" not in open_page("garden/basil")
    install("woven")
    assert "showcase-notice" in open_page("garden/basil")


def test_an_override_changes_the_body_class(install, open_page):
    install("woven")
    assert template_class(open_page("no-such-page")) == "error_message-pt"
    install("classic")
    assert template_class(open_page("no-such-page")).startswith("products-cmfplone")

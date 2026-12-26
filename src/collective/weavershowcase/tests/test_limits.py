"""Where a patch does nothing, or not the same as a viewlet or an override."""

import re
from importlib.resources import files

import pytest
import transaction
from plone.app.viewletmanager.interfaces import IViewletSettingsStorage
from plone.browserlayer.utils import register_layer
from Products.PageTemplates.ZopePageTemplate import ZopePageTemplate
from zope.component import getSiteManager
from zope.component import getUtility
from zope.configuration import xmlconfig
from zope.configuration.exceptions import ConfigurationError
from zope.i18n.simpletranslationdomain import SimpleTranslationDomain

from collective.weavershowcase.testing import ILimitsLayer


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
    assert "<li" not in (files("plone.app.layout") / "viewlets/sections.pt").read_text()
    navigation = open_page("").split('id="portal-globalnav"')[1].split("</ul>")[0]
    assert "<li" in navigation


def test_a_template_made_through_the_web_can_not_be_named(functional, portal, tmp_path):
    portal.portal_view_customizations._setObject("hello", ZopePageTemplate("hello", "<p>Hello</p>"))
    file = tmp_path / "weave.xml"
    file.write_text("""
<templates>
  <template id="my.hello" inherit="Products.CMFPlone:portal_view_customizations/hello">
    <xpath expr="//p" position="replace" />
  </template>
</templates>
""")
    zcml = f"""
<configure xmlns:plone="http://namespaces.plone.org/plone">
  <plone:weave file="{file}" />
</configure>
"""
    with pytest.raises(ConfigurationError, match="there is no such template"):
        xmlconfig.string(zcml, context=functional["configurationContext"])


def test_content_added_inside_an_element_with_tal_content_or_tal_replace_is_lost(portal):
    before_the_link = portal.unrestrictedTraverse("@@limits")().split("<a")[0]
    assert before_the_link.count("mine") == 2
    assert "added" not in before_the_link


def test_content_added_inside_a_translated_element_is_lost_in_the_translation(portal):
    page = portal.unrestrictedTraverse("@@limits")
    assert "<a>Read more<b>added</b></a>" in page()
    domain = SimpleTranslationDomain("garden", {("en", "read_more"): "Keep reading"})
    getSiteManager().registerUtility(domain, name="garden")
    assert "<a>Keep reading</a>" in page()


def test_a_patch_can_add_a_viewlet_manager_to_a_new_place(install, open_page):
    install("woven")
    before = open_page("garden/basil").count('id="showcase-related"')
    register_layer(ILimitsLayer, "collective.weavershowcase.limits")
    transaction.commit()
    page = open_page("garden/basil")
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

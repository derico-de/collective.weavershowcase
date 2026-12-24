"""The page frame of a site with Bulma."""

from plone.app.layout.viewlets.common import GlobalSectionsViewlet
from plone.app.theming.policy import ThemingPolicy


class WithoutTheme(ThemingPolicy):
    """Leaves out Barceloneta, because its CSS is Bootstrap."""

    def isThemeEnabled(self, settings=None):
        return False


class BulmaSectionsViewlet(GlobalSectionsViewlet):
    """The main navigation. Plone builds its markup in Python, where no patch reaches it."""

    _item_markup_template = (
        '<li class="{id} {li_class}">'
        '<a href="{url}" class="state-{review_state} {a_class}"{aria_haspopup}>{title}</a>{sub}'
        "</li>"
    )
    _subtree_markup_wrapper = '<ul class="navbar-dropdown">{out}</ul>'

    def customize_entry(self, entry, brain):
        self._set_classes(entry)

    def customize_tab(self, entry, tab):
        self._set_classes(entry)

    def _set_classes(self, entry):
        entry.update(li_class="", a_class="navbar-item")

    def render_item(self, item, path):
        if path == self.navtree_path and self.navtree.get(item["path"]):
            item.update(li_class="navbar-item has-dropdown is-hoverable", a_class="navbar-link")
        return super().render_item(item, path)

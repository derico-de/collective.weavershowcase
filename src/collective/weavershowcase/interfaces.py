"""Module where all interfaces, events and exceptions live."""

from zope.publisher.interfaces.browser import IDefaultBrowserLayer


class IShowcaseLayer(IDefaultBrowserLayer):
    """Sites that show the changes, whichever way they are made."""


class ICollectiveWeavershowcaseLayer(IShowcaseLayer):
    """Sites where the changes are made with plone.weaver patches."""


class IClassicLayer(IShowcaseLayer):
    """Sites where viewlets and template overrides make the same changes."""


class IBulmaPatchesLayer(IDefaultBrowserLayer):
    """Sites with the CSS framework Bulma, where patches add its classes."""


class ITailwindLayer(IDefaultBrowserLayer):
    """Sites where patches add utility classes of Tailwind CSS next to Bootstrap."""

"""Module where all interfaces, events and exceptions live."""

from zope.publisher.interfaces.browser import IDefaultBrowserLayer


class IShowcaseLayer(IDefaultBrowserLayer):
    """Sites that show the changes, whichever way they are made."""


class ICollectiveWeavershowcaseLayer(IShowcaseLayer):
    """Sites where the changes are made with plone.weaver patches."""


class IClassicLayer(IShowcaseLayer):
    """Sites where viewlets and template overrides make the same changes."""


class IBulmaLayer(IDefaultBrowserLayer):
    """Sites with the stylesheet of Bulma in place of Barceloneta."""


class IBulmaPatchesLayer(IBulmaLayer):
    """Sites where patches give the stock templates the classes of Bulma."""


class IBulmaTransformLayer(IBulmaLayer):
    """Sites where the classes are renamed in the finished page."""

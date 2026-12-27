"""Setup handlers for collective.weavershowcase."""

from Products.CMFPlone.interfaces import INonInstallable
from zope.interface import implementer


@implementer(INonInstallable)
class HiddenProfiles:
    """Hides profiles from the add-ons control panel."""

    def getNonInstallableProfiles(self):
        return [
            "collective.weavershowcase:bulma",
            "collective.weavershowcase:classic",
            "collective.weavershowcase:tailwind",
            "collective.weavershowcase:uninstall",
        ]

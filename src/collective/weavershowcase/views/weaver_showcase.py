"""An overview of all changes, with links to where they show."""

from Products.Five.browser import BrowserView

from collective.weavershowcase.cases import CASES
from collective.weavershowcase.interfaces import IClassicLayer


class WeaverShowcase(BrowserView):
    cases = CASES

    @property
    def is_classic(self):
        return IClassicLayer.providedBy(self.request)

    @property
    def patch_lines(self):
        return sum(case.patch_lines for case in self.cases)

    @property
    def replaced_lines(self):
        """Return the lines of all classic templates that a patch can replace."""
        return sum(case.classic_lines for case in self.cases if case.patch_id)

"""WeaverShowcase browser view.

Lists the changes of the showcase with the mechanism each one replaces
"""
from Products.Five.browser import BrowserView


class WeaverShowcase(BrowserView):
    """Lists the changes of the showcase with the mechanism each one replaces"""

    # If you need to override the template registered in configure.zcml:
    # index = ViewPageTemplateFile("weaver_showcase.pt")

    def __call__(self):
        return self.index()

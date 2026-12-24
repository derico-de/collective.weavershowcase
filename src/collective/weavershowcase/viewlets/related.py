"""RelatedViewlet viewlet.

A custom viewlet
"""
from plone.app.layout.viewlets.common import ViewletBase
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile


class RelatedViewlet(ViewletBase):
    """A custom viewlet"""

    index = ViewPageTemplateFile("related-viewlet.pt")

    def update(self):
        super().update()
        # Populate instance attributes used by the template here.

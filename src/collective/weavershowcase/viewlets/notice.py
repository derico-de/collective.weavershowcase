"""NoticeViewlet viewlet.

A custom viewlet
"""
from plone.app.layout.viewlets.common import ViewletBase
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile


class NoticeViewlet(ViewletBase):
    """A custom viewlet"""

    index = ViewPageTemplateFile("notice-viewlet.pt")

    def update(self):
        super().update()
        # Populate instance attributes used by the template here.

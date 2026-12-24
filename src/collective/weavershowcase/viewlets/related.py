"""Pages that share a tag with the current one."""

from plone import api
from plone.app.layout.viewlets.common import ViewletBase


class RelatedViewlet(ViewletBase):
    limit = 5

    def update(self):
        super().update()
        self.pages = self._pages()

    def _pages(self):
        tags = self.context.Subject()
        if not tags:
            return []
        brains = api.content.find(Subject=tags, sort_on="modified", sort_order="descending")
        own_uid = self.context.UID()
        return [brain for brain in brains[: self.limit + 1] if brain.UID != own_uid][: self.limit]

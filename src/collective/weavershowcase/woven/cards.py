from plone.app.contenttypes.browser.folder import FolderView
from plone.weaver.template import DerivedTemplate


class CardsView(FolderView):
    index = DerivedTemplate("weavershowcase.cards")

    def __call__(self):
        return self.index()

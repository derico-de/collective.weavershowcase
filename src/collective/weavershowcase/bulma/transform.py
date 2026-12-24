"""The alternative to patches: rename the classes in the finished page."""

from lxml import etree
from lxml import html
from plone.transformchain.interfaces import ITransform
from repoze.xmliter.serializer import XMLSerializer
from repoze.xmliter.utils import getHTMLSerializer
from zope.interface import implementer

from collective.weavershowcase.bulma.classes import BULMA


RENAMED = etree.XPath("//*[@class][not(ancestor-or-self::*[@id='edit-zone'])]")


@implementer(ITransform)
class RenameClassesTransform:
    """Also reaches the classes that Plone sets in Python, and those in rich text."""

    # After the theme, before plone.protect.
    order = 8900

    def __init__(self, published, request):
        self.request = request

    def transformBytes(self, result, encoding):
        return self.transformIterable([result.decode(encoding, "ignore")], encoding)

    def transformUnicode(self, result, encoding):
        return self.transformIterable([result], encoding)

    def transformIterable(self, result, encoding):
        content_type = self.request.response.getHeader("Content-Type") or ""
        if not content_type.startswith("text/html"):
            return None
        if not isinstance(result, XMLSerializer):
            result = getHTMLSerializer(result, pretty_print=False, encoding=encoding)
            result.serializer = html.tostring
        for element in RENAMED(result.tree):
            element.set("class", BULMA.rename(element.get("class"), element.tag))
        return result

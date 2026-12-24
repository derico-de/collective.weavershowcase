"""Example content, for a demo site, the tests and the benchmark."""

from io import BytesIO

from DateTime import DateTime
from PIL import Image
from plone import api
from plone.app.portlets.portlets import navigation
from plone.app.portlets.portlets import news
from plone.app.portlets.portlets import recent
from plone.app.textfield.value import RichTextValue
from plone.i18n.normalizer.interfaces import IURLNormalizer
from plone.namedfile.file import NamedBlobImage
from plone.portlets.interfaces import IPortletAssignmentMapping
from plone.portlets.interfaces import IPortletManager
from zope.component import getMultiAdapter
from zope.component import getUtility


HERBS = (
    "Basil Chives Coriander Dill Fennel Lovage Marjoram Mint Oregano Parsley Rosemary Sage Thyme"
)
VEGETABLES = "Beetroot Carrot Chard Courgette Kale Leek Onion Pea Pumpkin Radish Spinach Tomato"
PHOTOS = {"Seedlings": "#7a9e4f", "Raised bed": "#8b6b4a", "Harvest": "#c8553d"}
SENTENCE = "Sow {name} in loose soil, keep it moist and thin the seedlings after two weeks. "


def create_demo_content(portal):
    garden = _create(portal, "Folder", "Garden", "What grows in the kitchen garden.")
    for names, tag in ((HERBS, "Herb"), (VEGETABLES, "Vegetable")):
        for number, name in enumerate(names.split()):
            page = _create(garden, "Document", name, f"How to sow, water and harvest {name}.")
            page.text = _rich_text(SENTENCE.format(name=name) * 30)
            page.setSubject((tag, "Sunny" if number % 2 else "Shady"))
            if number % 3:
                page.creation_date = DateTime() - 60
            page.reindexObject()
    photos = _create(garden, "Folder", "Photos", "Pictures from the garden.")
    for name, color in PHOTOS.items():
        photo = _create(photos, "Image", name, f"{name} in May.")
        photo.image = NamedBlobImage(_picture(color), "image/png", f"{photo.getId()}.png")
        photo.reindexObject()
    garden_news = _create(portal, "Folder", "Garden news", "What is new in the garden.")
    for name in ("Open day in May", "Seed swap", "New compost bins"):
        item = _create(garden_news, "News Item", name, f"{name}: all neighbours are welcome.")
        item.text = _rich_text(SENTENCE.format(name="something new"))
    _add_portlets(portal)
    return garden


def _create(container, portal_type, title, description):
    name = getUtility(IURLNormalizer).normalize(title)
    content = api.content.create(container, portal_type, name, title, description=description)
    if api.content.get_state(content, default="published") != "published":
        api.content.transition(content, "publish")
    return content


def _rich_text(text):
    return RichTextValue(f"<p>{text}</p>", "text/html", "text/x-html-safe")


def _picture(color):
    picture = BytesIO()
    Image.new("RGB", (1200, 800), color).save(picture, "PNG")
    return picture.getvalue()


def _add_portlets(portal):
    for column, name, assignment in (
        ("plone.leftcolumn", "navigation", navigation.Assignment(topLevel=0)),
        ("plone.rightcolumn", "news", news.Assignment(state=())),
        ("plone.rightcolumn", "recent", recent.Assignment()),
    ):
        manager = getUtility(IPortletManager, name=column)
        assignments = getMultiAdapter((portal, manager), IPortletAssignmentMapping)
        if name not in assignments:
            assignments[name] = assignment

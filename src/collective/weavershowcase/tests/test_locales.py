"""The German catalog is complete, and the patches use it."""

import re
from pathlib import Path

import pytest
import transaction

import collective.weavershowcase


CATALOG = (
    Path(collective.weavershowcase.__file__).parent
    / "locales/de/LC_MESSAGES/collective.weavershowcase.po"
)


def test_every_message_has_a_german_text():
    messages = re.findall(r'^msgid "(.+)"\nmsgstr "(.*)"$', CATALOG.read_text(), re.M)
    assert messages
    assert [message for message, german in messages if not german] == []


@pytest.mark.parametrize(
    ("path", "german"),
    [
        ("", "Alle Änderungen ansehen"),
        ("garden/basil", "3 Min. Lesezeit"),
        ("garden/listing_view", "Seite 1 von 2"),
        ("@@weaver-showcase", "Zeilen kopierter Templates"),
    ],
)
def test_patches_are_translated(portal, install, open_page, path, german):
    portal.portal_registry["plone.available_languages"] = ["en", "de"]
    portal.portal_registry["plone.default_language"] = "de"
    install("woven")
    transaction.commit()
    assert german in open_page(path, manager=True)

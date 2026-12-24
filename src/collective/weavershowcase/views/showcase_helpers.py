"""What the changed templates have to calculate, the same for both variants."""

import re
from math import ceil

from Acquisition import aq_base
from DateTime import DateTime
from plone.app.textfield.interfaces import IRichTextValue
from Products.Five.browser import BrowserView


NEW_DAYS = 7
WORDS_PER_MINUTE = 200


class ShowcaseHelpers(BrowserView):
    def reading_minutes(self):
        text = getattr(aq_base(self.context), "text", None)
        if not IRichTextValue.providedBy(text):
            return 0
        words = re.sub(r"<[^>]+>", " ", text.raw).split()
        return ceil(len(words) / WORDS_PER_MINUTE)

    def is_new(self, created):
        return DateTime(created) > DateTime() - NEW_DAYS

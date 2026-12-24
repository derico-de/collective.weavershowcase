"""ShowcaseHelpers browser view.

What the changed templates have to calculate
"""
from Products.Five.browser import BrowserView


class ShowcaseHelpers(BrowserView):
    """What the changed templates have to calculate"""

    def __call__(self):
        return '<li class="heading">ShowcaseHelpers</li>'

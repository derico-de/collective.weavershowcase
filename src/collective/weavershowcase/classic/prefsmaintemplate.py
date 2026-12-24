from pathlib import Path

from Products.CMFPlone.controlpanel.browser import prefsmaintemplate


class PrefsMainTemplate(prefsmaintemplate.PrefsMainTemplate):
    """z3c.jbot does not reach this template: the view creates it anew on every request."""

    prefs_main_template_name = str(Path(__file__).with_name("prefsmaintemplate.pt"))

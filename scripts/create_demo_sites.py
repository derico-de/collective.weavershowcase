"""Create the sites Stock, Woven, Classic, Bulma and Tailwind. Run with ``invoke demo``."""

import transaction
from AccessControl.SecurityManagement import newSecurityManager
from plone.distribution.api import site as site_api
from Testing.makerequest import makerequest
from zope.component.hooks import setSite
from zope.globalrequest import setRequest

from collective.weavershowcase.demo import create_demo_content


# Change this where the Manager of the Zope root has another name.
MANAGER = "admin"
PROFILES = {
    "Stock": "",
    "Woven": "default",
    "Classic": "classic",
    "Bulma": "bulma",
    "Tailwind": "tailwind",
}

app = makerequest(app)  # noqa: F821
manager = app.acl_users.getUserById(MANAGER)
if manager is None:
    raise SystemExit(f"The Zope root has no user {MANAGER}. Create it with addzopeuser.")
app.REQUEST["PARENTS"] = [app]
setRequest(app.REQUEST)
newSecurityManager(None, manager.__of__(app.acl_users))
for site_id, profile in PROFILES.items():
    if site_id in app.objectIds():
        print(f"{site_id} exists already")
        continue
    site = site_api.create(
        app,
        "classic",
        {
            "site_id": site_id,
            "title": f"{site_id} Plone",
            "description": "",
            "default_language": "en",
            "portal_timezone": "UTC",
            "setup_content": False,
        },
    )
    setSite(site)
    create_demo_content(site)
    if profile:
        site.portal_setup.runAllImportStepsFromProfile(
            f"profile-collective.weavershowcase:{profile}"
        )
    transaction.commit()
    print(f"Created {site_id}")

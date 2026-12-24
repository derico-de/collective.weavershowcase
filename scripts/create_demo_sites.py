"""Create the sites Stock, Woven, Classic and Bulma. Run with ``invoke demo``."""

import transaction
from AccessControl.SecurityManagement import newSecurityManager
from plone.distribution.api import site as site_api
from Testing.makerequest import makerequest
from zope.component.hooks import setSite
from zope.globalrequest import setRequest

from collective.weavershowcase.demo import create_demo_content


PROFILES = {"Stock": "", "Woven": "default", "Classic": "classic", "Bulma": "bulma"}

app = makerequest(app)  # noqa: F821
app.REQUEST["PARENTS"] = [app]
setRequest(app.REQUEST)
# A fresh checkout has no user, because git ignores the file inituser.
if not app.acl_users.getUserById("admin"):
    app.acl_users._doAddUser("admin", "admin", ["Manager"], [])
newSecurityManager(None, app.acl_users.getUserById("admin").__of__(app.acl_users))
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

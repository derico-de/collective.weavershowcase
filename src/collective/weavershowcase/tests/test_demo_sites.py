import runpy
from pathlib import Path

import pytest
from AccessControl import getSecurityManager
from plone.distribution.api import site as site_api


SCRIPT = Path(__file__).parents[4] / "scripts" / "create_demo_sites.py"


class SiteCreationReached(Exception):
    pass


@pytest.fixture
def run_script(functional, monkeypatch):
    """Return a function that runs the script up to the creation of the first site."""

    def create(app, distribution, answers):
        raise SiteCreationReached(getSecurityManager().getUser().getId())

    monkeypatch.setattr(site_api, "create", create)
    return lambda: runpy.run_path(str(SCRIPT), init_globals={"app": functional["app"]})


def test_sites_are_created_as_the_existing_admin(run_script):
    with pytest.raises(SiteCreationReached, match="^admin$"):
        run_script()


def test_script_stops_without_the_user_and_creates_none(functional, run_script):
    users = functional["app"].acl_users
    users.users.removeUser("admin")

    with pytest.raises(SystemExit, match="admin"):
        run_script()

    assert users.getUserById("admin") is None

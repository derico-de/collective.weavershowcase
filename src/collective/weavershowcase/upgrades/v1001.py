"""Remove the layer of the classic twin."""


def upgrade(context):
    context.runImportStepFromProfile(
        "profile-collective.weavershowcase:default", "browserlayer", run_dependencies=False
    )

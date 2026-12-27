"""Remove the layer of the Tailwind example."""


def upgrade(context):
    context.runImportStepFromProfile(
        "profile-collective.weavershowcase:default", "browserlayer", run_dependencies=False
    )

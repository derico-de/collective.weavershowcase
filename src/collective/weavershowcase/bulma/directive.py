"""The ``showcase:renameClasses`` directive."""

from pathlib import Path

from plone.weaver.interfaces import IPatch
from plone.weaver.patch import Patch
from plone.weaver.patch import read_template
from zope.component.zcml import utility
from zope.configuration.fields import GlobalInterface
from zope.configuration.fields import GlobalObject
from zope.configuration.fields import Path as PathField
from zope.configuration.fields import Tokens
from zope.interface import Interface
from zope.schema import TextLine

from collective.weavershowcase.bulma.classes import ClassMap
from collective.weavershowcase.bulma.classes import RenameClasses


class IRenameClassesDirective(Interface):
    """Register a patch for each template that uses one of the classes."""

    file = PathField(title="Class map", description="Lines like btn = button.", required=True)
    packages = Tokens(title="Packages", value_type=GlobalObject(), required=True)
    layer = GlobalInterface(title="Browser layer", required=True)
    exclude = Tokens(
        title="Templates that keep their classes",
        description="In the way z3c.jbot names them, such as plone.app.layout.viewlets.menu.pt.",
        value_type=TextLine(),
        required=False,
    )


def rename_classes_directive(_context, file, packages, layer, exclude=()):
    operation = RenameClasses(ClassMap(Path(file).read_text()))
    for package in packages:
        for patch in patches_for(package, operation, layer, file):
            if patch.override_name not in exclude:
                utility(_context, provides=IPatch, component=patch, name=patch.id)


def patches_for(package, operation, layer, file):
    folder = Path(package.__path__[0]).resolve()
    for path in sorted(folder.rglob("*.pt")):
        name = f"{package.__name__}.{path.relative_to(folder).as_posix().replace('/', '.')}"
        if "tests" in path.parts:
            continue
        text = read_template(path)
        if operation.apply(text, name) != text:
            yield Patch(
                id=f"weavershowcase.bulma.classes.{name.removesuffix('.pt')}",
                mode="extension",
                template=str(path),
                override_name=name,
                layer=layer,
                depends=(),
                operations=(operation,),
                file=file,
            )

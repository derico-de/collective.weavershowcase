"""Bulma's names for the CSS classes of Bootstrap."""

import re
from pathlib import Path

from plone.weaver.markup import TemplateSource


EXPRESSION = re.compile(r"(\$\{[^}]*\})")
QUOTED = re.compile(r"'[^']*'|\"[^\"]*\"")
# ";;" is an escaped semicolon in TAL.
CLASS_STATEMENT = re.compile(r"(?:^|(?<=;))\s*class\s+((?:[^;]|;;)+)")


class ClassMap:
    """Renames CSS classes as a file with ``old = new`` lines says."""

    def __init__(self, text):
        self.names = {}
        for line in text.splitlines():
            old, equals, new = line.partition("=")
            if equals and not line.startswith("#"):
                self.names[old.strip()] = new.split()

    def new_names(self, name, tag=""):
        return self.names.get(f"{tag}.{name}", self.names.get(name, [name]))

    def rename(self, classes, tag=""):
        """``btn btn-primary`` becomes ``button is-primary``."""
        renamed = [new for name in classes.split() for new in self.new_names(name, tag)]
        return " ".join(dict.fromkeys(renamed))

    def rename_in_text(self, text, tag):
        """Rename in a part of an attribute, and keep the spaces around it."""
        return re.sub(r"[^\s'\"]+", lambda name: self.rename(name[0], tag), text)

    def rename_in_literals(self, expression, tag):
        """``'btn active' if x else ''`` becomes ``'button is-active' if x else ''``."""
        return QUOTED.sub(lambda literal: self.rename_in_text(literal[0], tag), expression)

    def rename_in_attribute(self, value, tag):
        """Rename in a ``class`` attribute of a template, ``${...}`` included."""
        if "$" not in value:
            return self.rename(value, tag)
        return "".join(
            self.rename_in_literals(part, tag)
            if part.startswith("${")
            else self.rename_in_text(part, tag)
            for part in EXPRESSION.split(value)
        )

    def rename_in_statement(self, statement, tag):
        """Rename in the ``class`` part of a ``tal:attributes`` statement."""

        def renamed(found):
            expression = found[1]
            is_string = expression.startswith("string:")
            rename = self.rename_in_attribute if is_string else self.rename_in_literals
            value = expression.removeprefix("string:")
            return found[0].replace(value, rename(value, tag))

        return CLASS_STATEMENT.sub(renamed, statement)


class RenameClasses:
    """An operation of a patch, like ``<xpath>``, but for all elements of a template."""

    def __init__(self, class_map):
        self.class_map = class_map

    def apply(self, text, patch_id):
        edits = []
        for element in TemplateSource(text).elements():
            for name, rename in (
                ("class", self.class_map.rename_in_attribute),
                ("tal:attributes", self.class_map.rename_in_statement),
            ):
                attribute = element.attributes.get(name)
                if attribute is None:
                    continue
                renamed = rename(attribute.value, element.name)
                if renamed != attribute.value:
                    source = text[attribute.start : attribute.end]
                    edits.append((attribute, source.replace(attribute.value, renamed)))
        for attribute, source in sorted(edits, key=lambda edit: -edit[0].start):
            text = text[: attribute.start] + source + text[attribute.end :]
        return text


BULMA = ClassMap((Path(__file__).parent / "classes.txt").read_text())


def bulma(classes, tag=""):
    """For templates that get their classes from Python."""
    return BULMA.rename(classes or "", tag)

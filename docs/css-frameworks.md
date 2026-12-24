# Another CSS framework in place of Bootstrap

Plone Blicca writes the classes of Bootstrap into its templates. This example
gives the same templates the classes of [Bulma](https://bulma.io) 1.0.4, with
patches of `plone.weaver`. The code is in
[`bulma/`](../src/collective/weavershowcase/bulma). The statements marked
"tested" have a test in `tests/test_bulma.py`.

## How it works

1. **A class map.** `classes.txt` has a line for each class, such as
   `btn-primary = is-primary`. A tag name in front limits a line to one element:
   `textarea.form-control = textarea`.
2. **One patch per template.** The directive `showcase:renameClasses` goes
   through the templates of the listed packages and registers a patch for each
   one that uses a class of the map. The patch also renames in `${...}` and in
   `tal:attributes`.
3. **Patches for the structure.** Bulma often needs other elements, not only
   other names. `structure.xml` has these patches, written by hand.

```xml
<showcase:renameClasses
    file="classes.txt"
    layer="collective.weavershowcase.interfaces.IBulmaPatchesLayer"
    packages="plone.app.layout plone.app.contenttypes"
    exclude="plone.app.layout.viewlets.toolbar.pt"
    />
```

`packages` and `exclude` decide which part of Plone changes. In the example the
editor toolbar keeps Bootstrap (tested), because Barceloneta has a stylesheet
of its own for it.

plone.weaver itself is not changed. A patch accepts any operation that has an
`apply` method, and `RenameClasses` is one.

## Names are the easy part

With the class map alone, all names are right and the page is still broken.
These things need a patch or CSS:

| Bootstrap | Bulma | Solution |
|---|---|---|
| `<ol class="breadcrumb">` | The class is on the `<nav>` around it, and the last entry needs an `<a>` | Patch |
| `<select class="form-select">` | An element with `.select` around the `<select>` | Patch |
| `active` on the `<li>` of a page number | `is-current` on the link | Patch |
| `<h1>` has a size | `<h1>` looks like text without `.title` | Patch |
| `.row` stretches every child | `.columns` needs `.column` on each child | CSS |
| A menu opens with `.show`, set by JavaScript | A menu opens with `.is-active` on its parent | CSS |

Barceloneta is Bootstrap too, so the example turns the theme off. What the theme
did besides has to come from somewhere else: the columns of the page, the marker
of required fields, and the class `pat-navigationmarker`, which marks the
current item in the navigation.

## What patches do not reach

- **Classes from Python.** Form widgets, buttons and status messages get their
  classes there. The patches rename them where the template prints them. The main
  navigation is built from strings in Python, so it has a viewlet class of its
  own. A few classes in the edit form are left: checkboxes, and the rich text
  field (tested).
- **Markup from JavaScript**, such as modal dialogs. Nothing on the server
  reaches it.
- **Text that editors write.** A table in a rich text field keeps the classes it
  has (tested).

## The alternative: rename in the finished page

`transform.py` uses the same class map, but on the finished page, in the
transform chain of Plone. It reaches everything that comes from the server, also
classes from Python and from editors (tested). It does its work again for every
request.

| | Patches | Transform |
|---|---|---|
| Classes in templates | Yes | Yes |
| Classes from Python | Where a template prints them | Yes |
| Text of editors | No | Yes |
| Other structure | Yes | Would need XSLT or Python |
| Only some templates | Yes | By selector, on every page |
| Cost for a visitor page | None that can be measured | 1 to 3 ms |
| Cost for a control panel | About 45 ms | 1 to 3 ms |
| Cost once per process | 0.9 s at startup, 5 s spread over the first use of 158 templates | None |

- To change **a part of Plone**, or where the structure differs, use patches.
- To rename **everywhere**, use the transform.
- Both can be combined: patches for the structure, the transform for the names.

If only the look should change, and not the markup, compile a stylesheet with
the selectors of Bootstrap and the look you want. Then nothing has to be renamed.

All numbers are in [`RESULTS-BULMA.md`](../benchmarks/RESULTS-BULMA.md).
Control panels are slow with patches because Plone makes a new template object
for `prefs_main_template` in every request, and `plone.weaver` weaves it again
each time.

## Try it

The Bulma example has a profile, `collective.weavershowcase:bulma`. It is hidden
in the Add-ons control panel. `invoke demo` creates a site `Bulma` with it.

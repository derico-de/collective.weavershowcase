# Another CSS framework in place of Bootstrap

Plone Blicca writes the classes of Bootstrap into its templates. This example
gives the same templates the classes of [Bulma](https://bulma.io) 1.0.4. It is
also the example for many small patches: 39 of them, with 98 changes.

It uses nothing but `<plone:weave>`, as the README of `plone.weaver` describes
it. The statements marked "tested" have a test in `tests/test_bulma.py` or
`tests/test_tailwind.py`.

## The files

All of them are in [`bulma/`](../src/collective/weavershowcase/bulma).

| File | What it does |
|---|---|
| `page.xml` | Patches for the page frame, viewlets and portlets |
| `listings.xml` | Patches for listings, page numbers and the search |
| `forms.xml` | Patches for form fields, buttons and the login |
| `controlpanels.xml` | Patches for the site setup |
| `static/bulma.min.css` | Bulma, unchanged |
| `static/plone.css` | What the theme did besides, and utility classes |
| `styles.pt` | A viewlet that loads both stylesheets |
| `theme.py`, `WithoutTheme` | Turns Barceloneta off, because it is Bootstrap |
| `theme.py`, `BulmaSectionsViewlet` | The main navigation. Plone builds it in Python, where no patch reaches it |

## Add a class

```xml
<template id="weavershowcase.bulma.tags" inherit="plone.app.layout:viewlets/keywords.pt"
          layer="collective.weavershowcase.interfaces.IBulmaPatchesLayer">
  <xpath expr="//a" position="attributes"><attribute name="class" add="button is-small is-primary is-outlined" /></xpath>
</template>
```

`add` keeps the classes of Bootstrap. Without its stylesheet they do nothing, and
JavaScript or another add-on may look for them.

Four cases need more than `add`:

| Case | Solution | Example |
|---|---|---|
| Both frameworks use the name, for different elements | Set the class, without `add` | `breadcrumbs`, `batch` |
| Bulma needs another element | Replace the element | The last entry in `breadcrumbs` |
| The class is in `tal:attributes` | Change `tal:attributes`, because it wins | `portlet-navigation` |
| Python sets the class | Set it again where the template prints it | `widget-text`, `widget-submit`, `message` |

The names in the last column are the ends of the patch ids.

## Many patches that stay fast

The changes are made in the source of a template, before Zope compiles it. After
the first use, Plone renders it like any other template. What is left for each
request is to look for the patches. These rules keep the cost small:

1. **One patch per template, with all its changes.** Each request looks through
   the registered patches, but not through their `<xpath>` elements. The patch
   for `search.pt` makes seven changes and counts once.
2. **Patch the template that others share.** `widget.pt` has the label of every
   form field, and `batchnavigation.pt` the page numbers of every listing.
3. **Write the class as text.** `add="button"` costs nothing later. An expression
   such as `${python:…}` runs each time, so it is only for classes that Python
   sets.
4. **Use CSS for utility classes.** `d-none` and `me-2` are in many templates and
   mean the same everywhere. `plone.css` has one rule for each.
5. **Leave out what nobody sees.** Many classes of Bootstrap, such as `nav-item`,
   have no counterpart in Bulma and need none.
6. **Give each patch a layer.** Other sites in the same process then keep the
   stock template.

Plone checks each patch when it starts, and stops if one does not fit. For
faster restarts, set `CHAMELEON_CACHE` as the README of `plone.weaver` describes.

| Cost of 39 patches | |
|---|---|
| For each request | 1 to 4 ms more than stock Plone without its theme, out of 20 to 85 ms |
| At startup | 2.4 s to check them |
| First request of the seven measured pages | 1.2 s more in total, once per process |

All numbers are in [`RESULTS.md`](../benchmarks/RESULTS.md), also for 1000 more
patches.

## What the example leaves out

- **Pages that are not patched**, such as the folder contents. They have only the
  classes of Bootstrap, so most of their design is missing.
- **The editor toolbar.** It keeps Bootstrap (tested), because Barceloneta has a
  stylesheet of its own for it.
- **Markup from JavaScript**, such as modal dialogs. No patch reaches it.
- **Text that editors write.** A table in a rich text field keeps the classes it
  has (tested).

If only the look should change, and not the markup, compile a stylesheet with
the selectors of Bootstrap and the look you want. Then no patch is needed.

## Try it

The Bulma example has a profile, `collective.weavershowcase:bulma`. It is hidden
in the Add-ons control panel. `invoke demo` creates a site `Bulma` with it.

## Tailwind CSS next to Bootstrap

To use a few classes of [Tailwind CSS](https://tailwindcss.com), you don't have
to replace the theme. This example keeps Barceloneta and adds classes with three
patches: a title that grows with the screen, listing entries with a shadow on
hover, and round tags. The files are in
[`tailwind/`](../src/collective/weavershowcase/tailwind).

```xml
<template id="weavershowcase.tailwind.title" inherit="Products.CMFPlone:browser/templates/title.pt"
          layer="collective.weavershowcase.interfaces.ITailwindLayer">
  <xpath expr="//h1" position="attributes">
    <attribute name="class" add="tw:text-4xl tw:md:text-6xl tw:font-black tw:tracking-tight" />
  </xpath>
</template>
```

Tailwind looks for class names in the weave file and writes a stylesheet with
just those. After a change to the classes, run `uv run invoke tailwind`. A test
fails if you forget it.

[`tailwind.css`](../src/collective/weavershowcase/tailwind/tailwind.css) makes
both frameworks work on one page:

| Setting | Why |
|---|---|
| `prefix(tw)` | Both have classes such as `border` and `rounded`, with different rules |
| No `preflight.css` | It resets headings, lists and links, which Barceloneta styles |
| No `layer(…)` | Rules in a layer lose to Bootstrap, which has none |
| `source(none)` and `@source` | Otherwise Tailwind also reads the patches for Bulma, and this page |

The stylesheet has to load after the theme, because the last rule wins (tested).

The profile is `collective.weavershowcase:tailwind`, and `invoke demo` creates a
site `Tailwind` with it.

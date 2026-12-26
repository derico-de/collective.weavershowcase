# Weaver Showcase

An example add-on for [Plone](https://plone.org) Blicca. It makes 26 changes to
stock Plone with patches of `plone.weaver`, and the same changes a second time
with viewlets, portlet renderers and template overrides. Blicca is the former
Plone Classic UI.

Use it to see what a patch looks like, to decide between a patch and a classic
mechanism, and to measure what patches cost. It is not meant for a real site.

## What it shows

- **Patches for many parts of Plone**: page frame, viewlets, listings, portlets,
  control panels, forms, login, search and the 404 page. See
  [`woven/`](src/collective/weavershowcase/woven).
- **The classic twin** of each patch, in
  [`classic/`](src/collective/weavershowcase/classic). Tests check that both
  give the same pages.
- **A comparison** on the site, at `@@weaver-showcase`: the mechanism, the number
  of lines and the better choice for each change.
- **An assessment** of what patches can replace, and what they can not:
  [docs/mechanisms.md](docs/mechanisms.md).
- **Many small patches that stay fast.** Stock Plone with the classes of Bulma in
  place of Bootstrap: [docs/css-frameworks.md](docs/css-frameworks.md).
- **A benchmark** with up to 1026 patches:
  [benchmarks/RESULTS.md](benchmarks/RESULTS.md).

## Requirements

- Plone 6.2 or later
- Python 3.11 or later
- `plone.weaver`, as a checkout next to this one

## Try it

```sh
uv sync --extra test
mkdir -p var/instance/var
uv run addzopeuser -c var/instance/etc/zope.conf admin <password>
uv run invoke demo
uv run invoke start
```

Skip `addzopeuser` if the instance already has a user `admin`.

`invoke demo` creates four sites with the same content:

| Site | Changes |
|---|---|
| <http://localhost:8080/Stock> | none |
| <http://localhost:8080/Woven> | with patches |
| <http://localhost:8080/Classic> | with viewlets and template overrides |
| <http://localhost:8080/Bulma> | with the CSS framework Bulma |

The script creates the sites as the user `admin` and stops if there is none. If
your Manager has another name, change `MANAGER` in
[`scripts/create_demo_sites.py`](scripts/create_demo_sites.py).

On a site of your own, activate "Weaver Showcase" in the Add-ons control panel.
The other two variants are hidden there. Their profiles are
`collective.weavershowcase:classic` and `collective.weavershowcase:bulma`.

## A patch

This adds the content type to each search result:

```xml
<template id="weavershowcase.search" inherit="Products.CMFPlone:browser/templates/search.pt"
          layer="collective.weavershowcase.interfaces.ICollectiveWeavershowcaseLayer">
  <xpath expr="//div[hasclass('result-title')]/a" position="after">
    <span class="showcase-type badge bg-light text-dark" tal:content="item/Type" i18n:translate="">Page</span>
  </xpath>
</template>
```

The classic twin needs a copy of `search.pt` with 332 lines.

Declare the `i18n`, `metal` and `tal` namespaces on `<templates>`, and write
characters such as `—` in place of `&mdash;`. plone.weaver does not need this,
but `i18ndude` skips the file otherwise and its texts are not translated.

## Development

```sh
uv run invoke test        # all tests
uv run invoke lint        # ruff
uv run invoke benchmark   # about three minutes, updates benchmarks/RESULTS.md
uv run invoke benchmark-bulma   # about a minute, updates benchmarks/RESULTS-BULMA.md
```

The benchmark starts one process each for stock Plone, the classic twin and the
patches. It measures the CPU time of whole requests.

## Author

Maik Derstappen, [derico.de](https://derico.de), <md@derico.de>

## License

GPL-2.0-or-later

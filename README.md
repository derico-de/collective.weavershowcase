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
- **Tailwind CSS next to Bootstrap**, in three patches that keep the theme:
  [docs/css-frameworks.md](docs/css-frameworks.md#tailwind-css-next-to-bootstrap).
- **A benchmark** of all variants but Tailwind, and of 1000 more patches:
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

`invoke demo` creates five sites with the same content:

| Site | Changes |
|---|---|
| <http://localhost:8080/Stock> | none |
| <http://localhost:8080/Woven> | with patches |
| <http://localhost:8080/Classic> | with viewlets and template overrides |
| <http://localhost:8080/Bulma> | with the CSS framework Bulma |
| <http://localhost:8080/Tailwind> | with some classes of Tailwind CSS |

The script creates the sites as the user `admin` and stops if there is none. If
your Manager has another name, change `MANAGER` in
[`scripts/create_demo_sites.py`](scripts/create_demo_sites.py).

On a site of your own, activate "Weaver Showcase" in the Add-ons control panel.
The other variants are hidden there. Their profiles are
`collective.weavershowcase:classic`, `collective.weavershowcase:bulma` and
`collective.weavershowcase:tailwind`.

## Selecting elements with CSS or XPath

In [`woven/forms.xml`](src/collective/weavershowcase/woven/forms.xml), the login
and search patches use CSS. The required-field and 404 patches use XPath.

This patch adds the content type after the link in each search result:

```xml
<template id="weavershowcase.search" inherit="Products.CMFPlone:browser/templates/search.pt"
          layer="collective.weavershowcase.interfaces.ICollectiveWeavershowcaseLayer">
  <xpath css:expr="div.result-title > a" position="after">
    <span class="showcase-type badge bg-light text-dark" tal:content="item/Type" i18n:translate="">Page</span>
  </xpath>
</template>
```

To select the same link with XPath, replace just the opening `<xpath>` tag:

```xml
<xpath expr="//div[hasclass('result-title')]/a" position="after">
```

Both selectors match one link in the template source. Plone repeats that link
and the badge for each result. The classic twin needs a copy of `search.pt`
with 332 lines.

For `i18ndude`, declare the namespaces you use on `<templates>`, including
`xmlns:css="http://namespaces.plone.org/diazo/css"` for CSS selectors. Write
characters such as `—` in place of `&mdash;`. Otherwise `i18ndude` skips the
file and its texts are not translated.

## Development

```sh
uv run invoke test        # all tests
uv run invoke lint        # ruff
uv run invoke benchmark   # about two minutes, updates benchmarks/RESULTS.md
uv run invoke tailwind    # builds the stylesheet of the Tailwind example, needs pnpm
```

The benchmark starts a process for each variant. It measures from outside: the
CPU time to load the ZCML, and of whole requests.

## Author

Maik Derstappen, [derico.de](https://derico.de), <md@derico.de>

## License

GPL-2.0-or-later

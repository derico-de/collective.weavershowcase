# What patches can replace

Plone Blicca has several ways to change its pages. This document says which of
them a patch of `plone.weaver` can replace, and where the classic way is the
better one. The showcase makes every change both ways, and
`tests/test_variants.py` checks that the pages are the same. The statements marked "tested" have a test in `tests/test_limits.py`.

## In short

| Mechanism | Use a patch? | Why |
|---|---|---|
| Template override (z3c.jbot) of a listing, control panel, form or error page | Yes | A few lines in place of a copy that misses every later change in Plone |
| `plone:portletRenderer` with a changed template | Yes | Same reason, and the stock renderer keeps its cache |
| New template for a stock viewlet | Yes | Same reason |
| Copy of a template with `metal:use-macro`, to get a new slot | Yes | A patch adds the slot |
| Viewlet that only adds markup | Either | About the same number of lines. A site manager can hide or move a viewlet, but not a patch |
| View that fills a slot of a stock macro | Either | A slot is already a clean interface. Derive a template where there is no slot |
| Many small changes to a small template | Either | The patch gets longer than the copy |
| Viewlet with logic, permissions or a content type | No | A patch has no class and no `for`, `view` or `permission` |
| Viewlet managers and content providers | No | They are places for other add-ons. A patch can add such a place |
| Portlets | No | Assignments, settings and permissions are not in a template |
| Control panels and their entries | No | Schema, form and `controlpanel.xml` are not in a template |
| A new design for a whole page | No | Nothing is left of the original that a patch could keep |

Of the 27 changes in the showcase, a patch is the better choice for 23, three
could go either way, and one stays a viewlet. The patches have 251 lines. The
classic twin has 2844 lines of templates for the same pages.

## Template overrides

This is what patches are for. The override of `search.pt` has 332 lines, to add
one `<span>`. The patch has six. When Plone changes the template, the
patch still applies, or Plone does not start and names the patch.

An override has two effects that a patch does not have:

- It changes the `template-…` class of `<body>`, so CSS for that page stops
  working (tested).
- Only one override can win. Patches of several add-ons add up.

z3c.jbot can not override `prefs_main_template`, the frame of all control
panels, because Plone makes a new template object for every request. The classic
twin registers its own view for it. A patch works, but see
[Performance](#performance).

## Viewlets

Use a patch for markup that belongs to one place in the page and needs no
Python: the reading time in the byline, the heading above the tags. Before, this
took an override of the template of a stock viewlet.

Keep the viewlet when

- it needs a class, a permission, or is for one content type only. "Pages with
  the same tags" is such a viewlet, and it is the same in both variants;
- a site manager should be able to hide or reorder it in `@@manage-viewlets`.
  A patch is not listed there (tested);
- it might fail. Plone replaces a broken viewlet with an error message. A broken
  patch in `main_template` breaks the page.

Both work together: a patch can add a viewlet manager to a place where stock
Plone has none (tested).

## Portlets

A patch replaces `plone:portletRenderer template="…"`. That directive has a side
effect: it replaces the `render` method, and with it the cache of the news and
the recent changes portlet. A patch keeps the cache.

The cache does not know about browser layers. After an add-on is activated, both
portlets can show the old HTML until the cache expires.

A patch does not make a new portlet and does not decide where one is shown.

## Macros and slots

A patch in a macro reaches every view that uses the macro. One patch of
`listing.pt` changes the standard, the summary and the card view (tested).

A patch in the default content of a slot is gone where a view fills the slot.
The badge "New" is in the standard view, but not in the summary view (tested).

To fill an existing slot, write a normal view with `metal:fill-slot`. To get a
new slot, patch it into the template, as the showcase does for `hero_slot`.

## Control panels

Patches fit well here. No viewlet manager exists inside most control panels, so
the only other way is a copy of 230 to 250 lines. One patch of
`controlpanel_layout.pt` reaches all panels made with `plone.app.registry`, also
those of other add-ons.

A new panel, its fields and its entry in the site setup stay as they are.

## Where a patch does nothing

- In content that Python builds, such as the main navigation (tested).
- In modal dialogs, for patches of `main_template`. They use
  `ajax_main_template` (tested).
- In templates made through the web (tested).
- Inside an element with `tal:content` or `tal:replace` (tested). Add the content
  before or after the element.
- Inside an element with `i18n:translate`, as soon as there is a translation
  (tested). This shows only in the other language.
- Outside the areas that the Diazo theme copies. Barceloneta copies the content
  of `#portal-header`, but not an element next to it. Viewlets have the same
  limit.

## Performance

Numbers from [benchmarks/RESULTS.md](../benchmarks/RESULTS.md): CPU time of whole
requests, with the Diazo theme, on a development machine. Differences of a few
ms are noise.

- **Visitor pages cost the same.** The page with 26 patches takes 67 ms, as in
  stock Plone, and 69 ms in the classic twin.
- **Many patches cost little.** Each request looks through all registered
  patches 31 to 81 times. With 1026 patches this takes 3 to 8 ms, with 26 less
  than 1 ms.
- **Control panels cost the same too, with a cache.** Plone makes a new template
  object for `prefs_main_template` in every request. plone.weaver keeps the woven
  template, so it does not weave it again (tested). The tables in `RESULTS.md`
  are from before this cache. They show the site setup 43 ms slower with patches.
  With the cache, the [Bulma example](../benchmarks/RESULTS-BULMA.md) has no such
  difference.
- **Startup takes longer.** Plone checks each patch when it starts: 2.7 seconds
  for 26 patches, 7.3 seconds for 100 more.
- **The first request of a template is slower.** Weaving and compiling the 23
  templates of the showcase takes 1.1 seconds, once per process. 100 patches on
  `main_template` alone take 0.4 seconds.

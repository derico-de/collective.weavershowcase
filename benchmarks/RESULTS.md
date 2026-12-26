# Benchmark results

Made by `uv run invoke benchmark`. Do not edit.

## CPU time per request, median in ms

Compare Bulma with the row above it, because it has no Diazo theme either.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock Plone | 50 | 39 | 36 | 23 | 61 | 90 | 71 |
| Classic twin | 52 | 41 | 37 | 25 | 63 | 94 | 75 |
| Showcase, 26 patches | 55 | 41 | 38 | 25 | 65 | 94 | 76 |
| Showcase and 1000 more | 55 | 44 | 40 | 27 | 70 | 94 | 76 |
| Stock Plone, theme off | 46 | 34 | 30 | 20 | 55 | 84 | 67 |
| Bulma, 39 patches, theme off | 48 | 37 | 33 | 21 | 59 | 85 | 70 |

## Once per process, in seconds

The first requests compile the templates. The 1000 patches are not in the ZCML time.

| Setup | Load the ZCML | First request of all 7 pages |
| --- | ---: | ---: |
| Stock Plone | 0.0 | 1.9 |
| Classic twin | 0.0 | 2.4 |
| Showcase, 26 patches | 2.5 | 2.7 |
| Showcase and 1000 more | 2.6 | 3.4 |
| Stock Plone, theme off | 0.0 | 1.8 |
| Bulma, 39 patches, theme off | 2.4 | 3.0 |


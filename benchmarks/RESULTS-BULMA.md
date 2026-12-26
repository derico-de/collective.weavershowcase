# Benchmark results for Bulma

Made by `uv run invoke benchmark-bulma`. Do not edit.

## CPU time per request, median in ms

Only stock Plone has the Diazo theme here. Compare the last row with the second.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock Plone | 31 | 37 | 37 | 25 | 68 | 89 | 74 |
| Bulma, no patches | 28 | 33 | 33 | 22 | 63 | 84 | 71 |
| Bulma, 39 patches | 28 | 34 | 33 | 22 | 64 | 85 | 71 |

## Work of plone.weaver in a request after the first one, in ms

| Work | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Look for patches | 0.4 | 0.4 | 0.4 | 0.5 | 1.0 | 0.4 | 0.6 |
| Weave again | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Once per process, in ms

| Step | ms |
| --- | ---: |
| Check 39 patches, 98 changes, at startup | 2539 |
| Weave and compile 39 templates on first use | 1082 |


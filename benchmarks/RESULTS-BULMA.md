# Benchmark results for Bulma

Made by `uv run invoke benchmark-bulma`. Do not edit.

## CPU time per request, median in ms

Only stock Plone has the Diazo theme here. Compare the last two rows with the second.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock Plone | 30 | 36 | 36 | 24 | 66 | 86 | 72 |
| Bulma, classes of Bootstrap | 27 | 32 | 32 | 21 | 62 | 81 | 69 |
| Renamed by patches | 27 | 32 | 32 | 21 | 62 | 82 | 68 |
| Renamed in the finished page | 29 | 34 | 34 | 23 | 63 | 84 | 70 |

## Classes of Bootstrap that are left in the page

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock Plone | 47 | 109 | 62 | 188 | 93 | 252 | 81 |
| Bulma, classes of Bootstrap | 29 | 91 | 44 | 170 | 75 | 234 | 63 |
| Renamed by patches | 0 | 0 | 0 | 0 | 5 | 0 | 0 |
| Renamed in the finished page | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Work of plone.weaver in a request after the first one, in ms

| Work | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Look for patches | 0.8 | 0.8 | 0.8 | 0.6 | 1.6 | 0.8 | 1.2 |
| Weave again | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Once per process, in ms

| Step | ms |
| --- | ---: |
| Make 163 patches at startup | 834 |
| Weave and compile 158 templates on first use | 4740 |


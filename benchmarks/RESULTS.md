# Benchmark results

Made by `uv run invoke benchmark`. Do not edit.

## CPU time per request, median in ms

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock Plone | 67 | 51 | 58 | 26 | 87 | 123 | 97 |
| Classic twin | 69 | 58 | 61 | 31 | 94 | 130 | 109 |
| plone.weaver, no patches | 67 | 52 | 57 | 28 | 89 | 122 | 94 |
| Showcase, 26 patches | 67 | 54 | 57 | 28 | 93 | 165 | 142 |
| Showcase and 100 more | 66 | 54 | 58 | 27 | 94 | 172 | 143 |
| Showcase and 500 more | 73 | 59 | 65 | 30 | 105 | 171 | 153 |
| Showcase and 1000 more | 75 | 59 | 66 | 30 | 99 | 183 | 156 |

## Looking for the patches of a request, in ms

Zope asks for them once for each template and macro it renders.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lookups per page | 43 | 43 | 42 | 31 | 81 | 34 | 55 |
| plone.weaver, no patches | 0.2 | 0.2 | 0.2 | 0.2 | 0.4 | 0.2 | 0.3 |
| Showcase, 26 patches | 0.4 | 0.4 | 0.5 | 0.3 | 0.7 | 0.4 | 0.6 |
| Showcase and 100 more | 0.8 | 0.8 | 0.9 | 0.5 | 1.9 | 0.8 | 1.1 |
| Showcase and 500 more | 2.0 | 2.2 | 2.1 | 1.7 | 4.5 | 2.2 | 3.0 |
| Showcase and 1000 more | 3.9 | 4.2 | 4.4 | 2.8 | 7.7 | 3.5 | 6.4 |

## Weaving in a request after the first one, in ms

Zero is what it should be: a woven template is kept in memory.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Showcase | 0 | 0 | 0 | 0 | 0 | 43 | 41 |

## Once per process, in ms

| Step | ms |
| --- | ---: |
| Check 26 patches at startup | 2726 |
| Check 100 more at startup | 7250 |
| Weave and compile 23 templates on first use | 1140 |
| Weave and compile main_template with 100 patches | 403 |


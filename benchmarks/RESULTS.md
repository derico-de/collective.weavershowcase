# Benchmark results

Made by `uv run invoke benchmark`. Do not edit.

## CPU time per request, median in ms

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock Plone | 65 | 54 | 60 | 28 | 89 | 125 | 96 |
| Classic twin | 67 | 55 | 59 | 30 | 94 | 129 | 101 |
| plone.weaver, no patches | 71 | 53 | 59 | 29 | 91 | 119 | 94 |
| Showcase, 26 patches | 71 | 52 | 56 | 27 | 92 | 178 | 144 |
| Showcase and 100 more | 67 | 54 | 60 | 27 | 92 | 172 | 141 |
| Showcase and 500 more | 73 | 58 | 61 | 31 | 99 | 175 | 144 |
| Showcase and 1000 more | 76 | 60 | 65 | 32 | 102 | 181 | 166 |

## Looking for the patches of a request, in ms

Zope asks for them once for each template and macro it renders.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lookups per page | 43 | 43 | 42 | 31 | 81 | 34 | 55 |
| plone.weaver, no patches | 0.3 | 0.2 | 0.2 | 0.2 | 0.4 | 0.2 | 0.3 |
| Showcase, 26 patches | 0.4 | 0.4 | 0.4 | 0.3 | 0.8 | 0.5 | 0.5 |
| Showcase and 100 more | 0.9 | 0.8 | 0.8 | 0.6 | 1.5 | 0.9 | 1.1 |
| Showcase and 500 more | 2.1 | 2.2 | 2.5 | 1.5 | 4.6 | 2.2 | 2.8 |
| Showcase and 1000 more | 4.2 | 4.0 | 4.2 | 2.4 | 7.7 | 3.9 | 5.7 |

## Weaving in a request after the first one, in ms

Zero is what it should be: a woven template is kept in memory.

| Setup | Page | Listing | Table | Search | Edit form | Site setup | Mail settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Showcase | 0 | 0 | 0 | 0 | 0 | 44 | 40 |

## Once per process, in ms

| Step | ms |
| --- | ---: |
| Check 26 patches at startup | 2806 |
| Weave and compile 23 templates on first use | 1188 |
| Weave and compile main_template with 100 patches | 440 |


"""Write what ``measure.py`` found to ``RESULTS.md``."""

import json
import sys
from pathlib import Path


HERE = Path(__file__).parent


def table(header, rows):
    lines = [header, ["---"] + ["---:"] * (len(header) - 1), *rows]
    return "\n".join(f"| {' | '.join(str(cell) for cell in line)} |" for line in lines)


def report(folder):
    stock, classic, woven = (
        json.loads((folder / f"{setup}.json").read_text())
        for setup in ("stock", "classic", "woven")
    )
    variants = {**stock["pages"], **classic["pages"], **woven["pages"]}
    names = {
        "stock": "Stock Plone",
        "classic": "Classic twin",
        "no patches": "plone.weaver, no patches",
        "showcase": f"Showcase, {woven['patches']} patches",
    }
    pages = list(variants["stock"])
    work = woven["work"]
    return "\n\n".join([
        "# Benchmark results",
        "Made by `uv run invoke benchmark`. Do not edit.",
        "## CPU time per request, median in ms",
        table(
            ["Setup", *pages],
            [
                [names.get(variant, variant.capitalize()), *(f"{ms:.0f}" for ms in times.values())]
                for variant, times in variants.items()
            ],
        ),
        "## Looking for the patches of a request, in ms",
        "Zope asks for them once for each template and macro it renders.",
        table(
            ["Setup", *pages],
            [["Lookups per page", *(work["showcase"][page]["lookups"] for page in pages)]]
            + [
                [
                    names.get(variant, variant.capitalize()),
                    *(f"{found[page]['lookup_ms']:.1f}" for page in pages),
                ]
                for variant, found in work.items()
            ],
        ),
        "## Weaving in a request after the first one, in ms",
        "Zero is what it should be: a woven template is kept in memory.",
        table(
            ["Setup", *pages],
            [["Showcase", *(f"{work['showcase'][page]['weave_ms']:.0f}" for page in pages)]],
        ),
        "## Once per process, in ms",
        table(
            ["Step", "ms"],
            [
                [f"Check {woven['patches']} patches at startup", woven["startup_ms"]],
                [
                    f"Check {woven['more_checks']['patches']} more at startup",
                    woven["more_checks"]["ms"],
                ],
                [
                    f"Weave and compile {woven['first_use']['templates']} templates on first use",
                    f"{woven['first_use']['ms']:.0f}",
                ],
                [
                    f"Weave and compile main_template with {woven['crowd']['patches']} patches",
                    f"{woven['crowd']['ms']:.0f}",
                ],
            ],
        ),
        "",
    ])


def bulma_report(folder):
    bulma = json.loads((folder / "bulma.json").read_text())
    pages = list(bulma["pages"]["Stock Plone"])
    return "\n\n".join([
        "# Benchmark results for Bulma",
        "Made by `uv run invoke benchmark-bulma`. Do not edit.",
        "## CPU time per request, median in ms",
        "Only stock Plone has the Diazo theme here. Compare the last two rows with the second.",
        table(
            ["Setup", *pages],
            [
                [variant, *(f"{ms:.0f}" for ms in times.values())]
                for variant, times in bulma["pages"].items()
            ],
        ),
        "## Classes of Bootstrap that are left in the page",
        table(
            ["Setup", *pages],
            [[variant, *left.values()] for variant, left in bulma["left"].items()],
        ),
        "## Work of plone.weaver in a request after the first one, in ms",
        table(
            ["Work", *pages],
            [
                [
                    "Look for patches",
                    *(f"{work['lookup_ms']:.1f}" for work in bulma["work"].values()),
                ],
                ["Weave again", *(f"{work['weave_ms']:.0f}" for work in bulma["work"].values())],
            ],
        ),
        "## Once per process, in ms",
        table(
            ["Step", "ms"],
            [
                [f"Make {bulma['patches']} patches at startup", bulma["startup_ms"]],
                [
                    f"Weave and compile {bulma['first_use']['templates']} templates on first use",
                    f"{bulma['first_use']['ms']:.0f}",
                ],
            ],
        ),
        "",
    ])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if (folder / "bulma.json").exists():
        (HERE / "RESULTS-BULMA.md").write_text(bulma_report(folder))
    else:
        (HERE / "RESULTS.md").write_text(report(folder))

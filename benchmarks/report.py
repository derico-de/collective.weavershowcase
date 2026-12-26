"""Write what ``measure.py`` found to ``RESULTS.md``."""

import json
import sys
from pathlib import Path


SETUPS = {
    "stock": "Stock Plone",
    "classic": "Classic twin",
    "woven": "Showcase, {patches} patches",
    "many": "Showcase and 1000 more",
    "stock-without-theme": "Stock Plone, theme off",
    "bulma": "Bulma, {patches} patches, theme off",
}


def table(header, rows):
    lines = [header, ["---"] + ["---:"] * (len(header) - 1), *rows]
    return "\n".join(f"| {' | '.join(str(cell) for cell in line)} |" for line in lines)


def report(folder):
    results = {}
    for setup, title in SETUPS.items():
        result = json.loads((folder / f"{setup}.json").read_text())
        results[title.format(**result)] = result
    pages = list(next(iter(results.values()))["pages"])
    return "\n\n".join([
        "# Benchmark results",
        "Made by `uv run invoke benchmark`. Do not edit.",
        "## CPU time per request, median in ms",
        "Compare Bulma with the row above it, because it has no Diazo theme either.",
        table(
            ["Setup", *pages],
            [
                [title, *(f"{ms:.0f}" for ms in result["pages"].values())]
                for title, result in results.items()
            ],
        ),
        "## Once per process, in seconds",
        "The first requests compile the templates. The 1000 patches are not in the ZCML time.",
        table(
            ["Setup", "Load the ZCML", f"First request of all {len(pages)} pages"],
            [
                [title, f"{result['startup']:.1f}", f"{result['first']:.1f}"]
                for title, result in results.items()
            ],
        ),
        "",
    ])


if __name__ == "__main__":
    (Path(__file__).parent / "RESULTS.md").write_text(report(Path(sys.argv[1])))

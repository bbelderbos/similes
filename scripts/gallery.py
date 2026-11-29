"""Render the README gallery: hook, mapping and takeaway slides of one simile in every look."""

import sys
import tempfile
from pathlib import Path

from PIL import Image

from similes.library import load_simile
from similes.models import Look
from similes.render import render_files

ROOT = Path(__file__).parent.parent
SLIDES = (0, 2, -1)  # hook, first mapping, takeaway
WIDTH, HEIGHT = 360, 450


def main(slug: str = "rust-ownership-book") -> None:
    out = ROOT / "docs" / "looks"
    out.mkdir(parents=True, exist_ok=True)
    simile = load_simile(ROOT / "library", slug)
    with tempfile.TemporaryDirectory() as tmp:
        for look in Look:
            pngs = [
                p for p in render_files(simile, look, Path(tmp)) if p.suffix == ".png"
            ]
            strip = Image.new("RGB", (WIDTH * len(SLIDES), HEIGHT))
            for i, n in enumerate(SLIDES):
                slide = Image.open(pngs[n]).resize(
                    (WIDTH, HEIGHT), Image.Resampling.LANCZOS
                )
                strip.paste(slide, (i * WIDTH, 0))
            strip.save(out / f"{look}.png", optimize=True)
            print(out / f"{look}.png")


if __name__ == "__main__":
    main(*sys.argv[1:])

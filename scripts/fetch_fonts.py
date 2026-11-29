"""Download the Google Fonts used by the looks (latin subset, woff2) plus their OFL licenses."""

import re
import urllib.request
from pathlib import Path

FAMILIES = {
    "Instrument Serif": "ital@0;1",
    "Inter": "wght@400;600;800",
    "JetBrains Mono": "wght@400;700;800",
    "DM Serif Display": "",
    "Source Serif 4": "wght@400;700",
    "Courier Prime": "wght@400;700",
    "EB Garamond": "ital,wght@0,500;1,500",
    "Caveat": "wght@600",
    "IBM Plex Mono": "wght@400;500",
    "Space Grotesk": "wght@500;700",
    "Fraunces": "ital,wght@0,600;1,600",
    "Lora": "ital,wght@0,400;1,400",
    "Big Shoulders Display": "wght@800",
    "Zilla Slab": "wght@400;700",
    "Work Sans": "wght@400;600",
    "Patrick Hand": "",
    "Playfair Display": "ital,wght@0,800;1,800",
    "Archivo Black": "",
    "Archivo": "wght@400;700",
    "Space Mono": "wght@400;700",
    "Syne": "wght@700;800",
    "Unbounded": "wght@700",
    "Cormorant Garamond": "ital,wght@0,600;1,600",
}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/130 Safari/537.36"
OUT = Path(__file__).parent.parent / "src" / "similes" / "fonts"
FACE = re.compile(
    r"/\* (?P<subset>[\w-]+) \*/\s*@font-face \{(?P<body>.*?)\}", re.DOTALL
)


def field(pattern: str, text: str) -> str:
    match = re.search(pattern, text)
    if match is None:
        raise ValueError(f"{pattern!r} not found in @font-face: {text}")
    return match[1]


def get(url: str) -> bytes:
    return urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": UA})
    ).read()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    faces, licenses = [], []
    for family, axes in FAMILIES.items():
        query = family.replace(" ", "+") + (f":{axes}" if axes else "")
        css = get(
            f"https://fonts.googleapis.com/css2?family={query}&display=swap"
        ).decode()
        for match in FACE.finditer(css):
            if match["subset"] != "latin":
                continue
            body = match["body"]
            style = field(r"font-style: (\w+)", body)
            weight = field(r"font-weight: (\d+)", body)
            url = field(r"url\((\S+?)\)", body)
            name = f"{family.lower().replace(' ', '-')}-{weight}-{style}.woff2"
            (OUT / name).write_bytes(get(url))
            faces.append(
                f'@font-face {{ font-family: "{family}"; font-style: {style}; '
                f'font-weight: {weight}; src: url("fonts/{name}") format("woff2"); }}'
            )
        slug = family.lower().replace(" ", "")
        licenses.append(
            f"== {family} ==\n"
            + get(
                f"https://raw.githubusercontent.com/google/fonts/main/ofl/{slug}/OFL.txt"
            ).decode()
        )
    (OUT / "fonts.css").write_text("\n".join(faces) + "\n")
    (OUT / "LICENSES.txt").write_text("\n\n".join(licenses))
    print(f"{len(faces)} faces -> {OUT}")


if __name__ == "__main__":
    main()

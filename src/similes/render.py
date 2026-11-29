import base64
import mimetypes
import re
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
from playwright.sync_api import sync_playwright
from pygments import highlight
from pygments.formatters.html import HtmlFormatter
from pygments.lexers import get_lexer_by_name

from similes.models import Lang, Look, Simile

WIDTH, HEIGHT = 1080, 1350
PACKAGE = Path(str(files("similes")))
_env = Environment(
    loader=FileSystemLoader(PACKAGE / "templates"),
    autoescape=select_autoescape(["html"]),
)
_env.filters["highlight"] = lambda code, lang: Markup(
    highlight(code, get_lexer_by_name(lang), HtmlFormatter(nowrap=True))
)


class RenderError(Exception):
    pass


OVERFLOW_JS = """
() => [...document.querySelectorAll('.slide')].flatMap((slide, i) => {
  const box = slide.getBoundingClientRect();
  const footer = slide.querySelector('.footer').getBoundingClientRect();
  const parts = [...slide.querySelectorAll('.photo, .label, .title, .body, .code, .diagram, .broken, .map')];
  const top = Math.min(...parts.map(el => el.getBoundingClientRect().top));
  const bottom = Math.max(...parts.map(el => el.getBoundingClientRect().bottom));
  return top < box.top + 40 || bottom > footer.top - 20 ? [i + 1] : [];
})
"""


@dataclass(frozen=True)
class Slide:
    kind: str
    label: str
    title: str
    body: str = ""
    code: str = ""
    source: str = ""
    target: str = ""
    pairs: tuple[tuple[str, str], ...] = ()


LABELS = {
    Lang.EN: {
        "simile": "Think of it like this",
        "of": "of",
        "breaks": "Where it breaks",
        "takeaway": "Takeaway",
        "cta": "Next",
    },
    Lang.ES: {
        "simile": "Piénsalo así",
        "of": "de",
        "breaks": "Dónde falla",
        "takeaway": "Para llevarte",
        "cta": "Siguiente",
    },
}


def build_slides(simile: Simile, cta: str = "") -> list[Slide]:
    label = LABELS[simile.lang]
    n = len(simile.mapping)
    slides = [
        Slide("hook", simile.concept, simile.hook),
        Slide("simile", label["simile"], simile.simile),
        *(
            Slide(
                "mapping",
                f"{i} {label['of']} {n}",
                f"{m.source} → {m.target}",
                m.detail,
                m.code,
                source=m.source,
                target=m.target,
            )
            for i, m in enumerate(simile.mapping, start=1)
        ),
        Slide("breaks", label["breaks"], simile.breaks_down),
        Slide(
            "takeaway",
            label["takeaway"],
            simile.takeaway,
            pairs=tuple((m.source, m.target) for m in simile.mapping),
        ),
    ]
    if cta:
        slides.append(Slide("cta", label["cta"], cta))
    return slides


def _data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


FONTS = PACKAGE / "fonts"
_FONT_FACE = re.compile(
    r'@font-face \{ font-family: "(?P<family>[^"]+)";.*?url\("fonts/(?P<file>[^"]+)"\).*?\}'
)


def _font_faces(css: str) -> str:
    """@font-face rules for the families this CSS uses, with fonts inlined as data URIs."""
    faces = []
    for match in _FONT_FACE.finditer((FONTS / "fonts.css").read_text()):
        if f'"{match["family"]}"' in css:
            data = base64.b64encode((FONTS / match["file"]).read_bytes()).decode()
            faces.append(
                match[0].replace(
                    f"fonts/{match['file']}", f"data:font/woff2;base64,{data}"
                )
            )
    return "\n".join(faces)


def render_html(simile: Simile, look: Look, cta: str = "") -> str:
    theme = (PACKAGE / "themes" / f"{look}.css").read_text()
    css = _font_faces(theme) + "\n" + theme
    image = _data_uri(simile.image) if simile.image else ""
    return _env.get_template("carousel.html").render(
        simile=simile, slides=build_slides(simile, cta), css=css, look=look, image=image
    )


def render_files(
    simile: Simile, look: Look, out_dir: Path, cta: str = ""
) -> list[Path]:
    """Write one PNG per slide plus a combined PDF; return the written paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html = render_html(simile, look, cta)
    written = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        page.set_content(html, wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        if overflowing := page.evaluate(OVERFLOW_JS):
            browser.close()
            raise RenderError(
                f"{simile.slug} ({look}): text overflows slide(s) {overflowing}"
            )
        for i, slide in enumerate(page.locator(".slide").all(), start=1):
            path = out_dir / f"{simile.slug}-{look}-{i:02d}.png"
            slide.screenshot(path=path)
            written.append(path)
        pdf = out_dir / f"{simile.slug}-{look}.pdf"
        page.pdf(
            path=pdf, width=f"{WIDTH}px", height=f"{HEIGHT}px", print_background=True
        )
        written.append(pdf)
        browser.close()
    return written

import pytest

from similes.models import Lang, Look, Simile
from similes.render import RenderError, build_slides, render_files, render_html
from tests.test_library import PNG_1PX
from tests.test_models import VALID


@pytest.fixture
def simile():
    return Simile.model_validate(VALID)


def test_arc_order_without_cta(simile):
    kinds = [s.kind for s in build_slides(simile)]
    assert kinds == [
        "hook",
        "simile",
        "mapping",
        "mapping",
        "mapping",
        "breaks",
        "takeaway",
    ]


def test_cta_appends_final_slide(simile):
    slides = build_slides(simile, cta="Join the cohort")
    assert slides[-1].kind == "cta"
    assert slides[-1].title == "Join the cohort"


def test_mapping_slide_carries_code(simile):
    mapping_slides = [s for s in build_slides(simile) if s.kind == "mapping"]
    assert mapping_slides[1].code == "repo.get(42)"


def test_mapping_slide_carries_source_and_target(simile):
    first = next(s for s in build_slides(simile) if s.kind == "mapping")
    assert (first.source, first.target) == ("Librarian", "Repository")


def test_takeaway_slide_recaps_every_pair(simile):
    takeaway = next(s for s in build_slides(simile) if s.kind == "takeaway")
    assert takeaway.pairs == tuple((m.source, m.target) for m in simile.mapping)


def test_mapping_renders_as_diagram_between_worlds(simile):
    html = render_html(simile, Look.PLAIN)
    assert html.count('class="diagram"') == 3
    assert '<div class="card-label">libraries</div>' in html
    assert '<div class="card-label">Repository pattern</div>' in html


def test_takeaway_renders_recap_map(simile):
    html = render_html(simile, Look.PLAIN)
    assert html.count('class="map-row"') == 3


def test_breaks_slide_shows_broken_link(simile):
    assert 'class="broken"' in render_html(simile, Look.PLAIN)


@pytest.mark.parametrize("look", list(Look))
def test_every_look_renders_all_slides(simile, look):
    html = render_html(simile, look, cta="Follow for more")
    assert html.count('class="slide ') == 8
    assert f"/* look: {look} */" in html


def test_render_files_writes_pngs_and_pdf(simile, tmp_path):
    paths = render_files(simile, Look.NOIR, tmp_path, cta="Follow")
    assert [p.suffix for p in paths] == [".png"] * 8 + [".pdf"]
    assert all(p.stat().st_size > 0 for p in paths)


def test_overflowing_text_is_rejected(tmp_path):
    # model_copy skips validation, so text past the word budget reaches the renderer
    wordy = Simile.model_validate(VALID).model_copy(
        update={"breaks_down": "word " * 400}
    )
    with pytest.raises(RenderError, match=r"overflows slide\(s\) \[6\]"):
        render_files(wordy, Look.PLAIN, tmp_path)


def test_code_is_highlighted_as_python_by_default(simile):
    html = render_html(simile, Look.PLAIN)
    assert '<span class="n">repo</span>' in html


def test_code_lang_switches_lexer():
    rust = Simile.model_validate(
        VALID
        | {
            "code_lang": "rust",
            "mapping": [{"source": "a", "target": "b", "code": "let x = 1;"}] * 3,
        }
    )
    assert '<span class="kd">let</span>' in render_html(rust, Look.NOIR)


def test_unknown_code_lang_rejected():
    with pytest.raises(ValueError):
        Simile.model_validate(VALID | {"code_lang": "klingon"})


def test_spanish_labels(simile):
    spanish = simile.model_copy(update={"lang": Lang.ES})
    labels = [s.label for s in build_slides(spanish, cta="Sígueme")]
    assert labels[1:3] == ["Piénsalo así", "1 de 3"]
    assert labels[-3:] == ["Dónde falla", "Para llevarte", "Siguiente"]


def test_html_lang_attribute(simile):
    assert '<html lang="es">' in render_html(
        simile.model_copy(update={"lang": Lang.ES}), Look.PLAIN
    )


def test_image_embedded_on_hook_and_simile_slides(simile, tmp_path):
    path = tmp_path / "car.png"
    path.write_bytes(PNG_1PX)
    html = render_html(simile.model_copy(update={"image": path}), Look.NOIR)
    assert html.count('class="photo"') == 2
    assert "data:image/png;base64," in html


def test_no_image_no_photo(simile):
    assert 'class="photo"' not in render_html(simile, Look.NOIR)


@pytest.mark.parametrize("look", list(Look))
def test_fonts_are_inlined_not_fetched(simile, look):
    html = render_html(simile, look)
    assert "googleapis" not in html
    assert "data:font/woff2;base64," in html


def test_only_fonts_used_by_the_look_are_inlined(simile):
    html = render_html(simile, Look.TERMINAL)
    assert 'font-family: "JetBrains Mono"' in html
    assert 'font-family: "Playfair Display"' not in html

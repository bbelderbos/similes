from pathlib import Path

from similes import mcp_server
from similes.models import Genre, Look
from tests.test_library import TOML


def test_list_looks_covers_genres_and_looks():
    looks = mcp_server.list_looks()
    assert len(looks["looks"]) == 16
    assert looks["genres"]["fable"] == "fable"


def test_validate_accepts_good_toml():
    assert mcp_server.validate_simile(TOML, "repository-pattern") == {
        "ok": True,
        "errors": [],
    }


def test_validate_reports_budget_errors():
    result = mcp_server.validate_simile(
        TOML.replace(
            'takeaway = "Ask by meaning, not location."', f'takeaway = "{"word " * 13}"'
        ),
        "x",
    )
    assert result["ok"] is False
    assert any("takeaway" in e and "budget is 12" in e for e in result["errors"])


def test_genre_voice_returns_guide():
    assert "Hard-boiled" in mcp_server.genre_voice(Genre.NOIR)


def test_simile_prompt_includes_instructions_and_rubric():
    prompt = mcp_server.simile("pytest fixtures")
    assert "pytest fixtures" in prompt
    assert "## 1. Interview" in prompt
    assert "Word budgets" in prompt


def test_render_simile_writes_files(tmp_path: Path):
    paths = mcp_server.render_simile(
        TOML, "repository-pattern", look=Look.NOIR, out_dir=str(tmp_path)
    )
    assert paths[-1].endswith("repository-pattern-noir.pdf")
    assert all(Path(p).exists() for p in paths)

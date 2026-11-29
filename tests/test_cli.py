from typer.testing import CliRunner

from similes.cli import app
from tests.test_library import TOML

runner = CliRunner()


def test_list_shows_slug_genre_concept(tmp_path):
    (tmp_path / "repository-pattern.toml").write_text(TOML)
    result = runner.invoke(app, ["list", "--library", str(tmp_path)])
    assert result.exit_code == 0
    assert "repository-pattern" in result.output
    assert "plain" in result.output
    assert "Repository pattern" in result.output


def test_render_unknown_slug_exits_with_error(tmp_path):
    result = runner.invoke(app, ["render", "nope", "--library", str(tmp_path)])
    assert result.exit_code == 1
    assert "nope" in result.output


def test_list_reports_invalid_file_without_traceback(tmp_path):
    (tmp_path / "broken.toml").write_text('concept = "x"')
    result = runner.invoke(app, ["list", "--library", str(tmp_path)])
    assert result.exit_code == 1
    assert "broken.toml" in result.output

import tomllib
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from pydantic import ValidationError

from similes.library import LibraryError, parse_simile
from similes.models import Genre, Look
from similes.render import PACKAGE, RenderError, render_files

server = MCPServer(
    name="similes",
    instructions="Turn a concept into an original teaching simile and render it as a 4:5 carousel. "
    "Start with the `simile` prompt; it interviews the teacher before anything is drafted.",
)


def _errors(exc: Exception) -> list[str]:
    if isinstance(exc, ValidationError):
        return [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()]
    return [str(exc)]


@server.prompt()
def simile(concept: str) -> str:
    """Interview the teacher, draft, critique and render a simile for a concept."""
    instructions = (PACKAGE / "prompts" / "simile.md").read_text()
    rubric = (PACKAGE / "prompts" / "rubric.md").read_text()
    return f"Concept: {concept}\n\n{instructions}\n\n---\n\n{rubric}"


@server.tool()
def list_looks() -> dict:
    """The 16 looks and the default look per genre."""
    return {
        "looks": [look.value for look in Look],
        "genres": {g.value: g.default_look.value for g in Genre},
    }


@server.tool()
def genre_voice(genre: Genre) -> str:
    """Voice rules for rewriting a simile in a genre."""
    return (PACKAGE / "genres" / f"{genre}.md").read_text()


@server.tool()
def validate_simile(toml_text: str, slug: str) -> dict:
    """Check a simile's TOML against the schema and word budgets."""
    try:
        parse_simile(toml_text, slug, Path.cwd())
    except (tomllib.TOMLDecodeError, ValidationError, LibraryError) as exc:
        return {"ok": False, "errors": _errors(exc)}
    return {"ok": True, "errors": []}


@server.tool()
def render_simile(
    toml_text: str,
    slug: str,
    look: Look | None = None,
    cta: str = "",
    out_dir: str = "~/Downloads/similes",
) -> list[str]:
    """Render a validated simile to PNG slides and a PDF; returns the file paths."""
    try:
        simile = parse_simile(toml_text, slug, Path.cwd())
        paths = render_files(
            simile,
            look or simile.genre.default_look,
            Path(out_dir).expanduser() / slug,
            cta,
        )
    except (tomllib.TOMLDecodeError, ValidationError, LibraryError, RenderError) as exc:
        raise ValueError("; ".join(_errors(exc))) from exc
    return [str(p) for p in paths]


def main() -> None:
    server.run()

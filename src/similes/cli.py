from pathlib import Path
from typing import Annotated

import typer

from similes.library import LibraryError, list_similes, load_simile
from similes.models import Look
from similes.render import RenderError, render_files

app = typer.Typer(no_args_is_help=True)
LibraryOpt = Annotated[Path, typer.Option(help="Folder with <slug>.toml files")]


@app.command("list")
def list_command(library: LibraryOpt = Path("library")) -> None:
    """List similes in the library."""
    try:
        similes = list_similes(library)
    except LibraryError as exc:
        typer.echo(exc, err=True)
        raise typer.Exit(1) from exc
    for simile in similes:
        typer.echo(f"{simile.slug:<28} {simile.genre:<11} {simile.concept}")


@app.command()
def render(
    slug: str,
    theme: Annotated[
        Look | None, typer.Option(help="Look; defaults to the genre's")
    ] = None,
    cta: Annotated[str, typer.Option(help="Text for the final slide")] = "",
    library: LibraryOpt = Path("library"),
    out: Annotated[Path, typer.Option(help="Output root")] = Path("out"),
) -> None:
    """Render a simile to PNG slides and a PDF."""
    try:
        simile = load_simile(library, slug)
    except LibraryError as exc:
        typer.echo(exc, err=True)
        raise typer.Exit(1) from exc
    look = theme or simile.genre.default_look
    try:
        paths = render_files(simile, look, out / slug, cta)
    except RenderError as exc:
        typer.echo(exc, err=True)
        raise typer.Exit(1) from exc
    for path in paths:
        typer.echo(path)

import tomllib
from pathlib import Path

from pydantic import ValidationError

from similes.models import Simile


class LibraryError(Exception):
    pass


def parse_simile(text: str, slug: str, base: Path) -> Simile:
    """Validate TOML text as a simile; a relative image path resolves against base."""
    data = tomllib.loads(text)
    simile = Simile.model_validate(data | {"slug": slug})
    if simile.image is None:
        return simile
    image = base / simile.image
    if not image.is_file():
        raise LibraryError(f"image not found: {image}")
    return simile.model_copy(update={"image": image})


def load_simile(library: Path, slug: str) -> Simile:
    path = library / f"{slug}.toml"
    if not path.exists():
        raise LibraryError(f"No simile '{slug}' in {library}")
    try:
        return parse_simile(path.read_text(), slug, library)
    except (tomllib.TOMLDecodeError, ValidationError, LibraryError) as exc:
        raise LibraryError(f"{path.name}: {exc}") from exc


def list_similes(library: Path) -> list[Simile]:
    return [load_simile(library, path.stem) for path in sorted(library.glob("*.toml"))]

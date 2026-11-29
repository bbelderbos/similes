import tomllib
from pathlib import Path

from pydantic import ValidationError

from similes.models import Simile


class LibraryError(Exception):
    pass


def load_simile(library: Path, slug: str) -> Simile:
    path = library / f"{slug}.toml"
    if not path.exists():
        raise LibraryError(f"No simile '{slug}' in {library}")
    try:
        data = tomllib.loads(path.read_text())
        simile = Simile.model_validate(data | {"slug": slug})
    except (tomllib.TOMLDecodeError, ValidationError) as exc:
        raise LibraryError(f"{path.name}: {exc}") from exc
    if simile.image is None:
        return simile
    image = library / simile.image
    if not image.is_file():
        raise LibraryError(f"{path.name}: image not found: {image}")
    return simile.model_copy(update={"image": image})


def list_similes(library: Path) -> list[Simile]:
    return [load_simile(library, path.stem) for path in sorted(library.glob("*.toml"))]

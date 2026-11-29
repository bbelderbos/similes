import pytest

from similes.library import LibraryError, list_similes, load_simile

TOML = """
concept = "Repository pattern"
simile = "A repository is like a librarian."
audience = "Python devs"
aha = "Logic should not know where data lives"
source_world = "libraries"
genre = "plain"
hook = "Your service layer knows too much."
breaks_down = "A librarian can refuse you."
takeaway = "Ask by meaning, not location."

[[mapping]]
source = "Librarian"
target = "Repository"

[[mapping]]
source = "Title"
target = "id"

[[mapping]]
source = "Shelves"
target = "Storage"
"""


@pytest.fixture
def library(tmp_path):
    (tmp_path / "repository-pattern.toml").write_text(TOML)
    return tmp_path


def test_load_uses_filename_as_slug(library):
    simile = load_simile(library, "repository-pattern")
    assert simile.slug == "repository-pattern"
    assert len(simile.mapping) == 3


def test_missing_slug_raises(library):
    with pytest.raises(LibraryError, match="nope"):
        load_simile(library, "nope")


def test_invalid_file_names_the_file(library):
    (library / "broken.toml").write_text('concept = "x"')
    with pytest.raises(LibraryError, match="broken.toml"):
        load_simile(library, "broken")


def test_list_returns_all_sorted(library):
    (library / "another.toml").write_text(TOML)
    assert [s.slug for s in list_similes(library)] == ["another", "repository-pattern"]


PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082"
)


def test_image_resolved_relative_to_library(library):
    (library / "images").mkdir()
    (library / "images" / "car.png").write_bytes(PNG_1PX)
    (library / "with-image.toml").write_text(f'image = "images/car.png"\n{TOML}')
    simile = load_simile(library, "with-image")
    assert simile.image == library / "images" / "car.png"


def test_missing_image_names_the_file(library):
    (library / "no-image.toml").write_text(f'image = "images/nope.jpg"\n{TOML}')
    with pytest.raises(LibraryError, match="nope.jpg"):
        load_simile(library, "no-image")

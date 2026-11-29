import pytest
from pydantic import ValidationError

from similes.models import Genre, Look, Simile

VALID = {
    "slug": "repository-pattern",
    "concept": "Repository pattern",
    "simile": "A repository is like a librarian.",
    "audience": "Python devs who mix SQL into business logic",
    "aha": "Business logic should not know where data lives",
    "source_world": "libraries",
    "genre": "plain",
    "hook": "Your service layer knows too much about SQL.",
    "mapping": [
        {"source": "Librarian", "target": "Repository"},
        {"source": "Asking by title", "target": "repo.get(id)", "code": "repo.get(42)"},
        {"source": "Shelves and catalog", "target": "SQLite, Postgres, dict"},
    ],
    "breaks_down": "A librarian can refuse you; a repository should not hide errors.",
    "takeaway": "Ask for data by meaning, not by location.",
}


def test_valid_simile_loads():
    simile = Simile.model_validate(VALID)
    assert simile.genre is Genre.PLAIN
    assert simile.mapping[1].code == "repo.get(42)"


@pytest.mark.parametrize("count", [2, 6])
def test_mapping_needs_three_to_five_items(count):
    data = VALID | {"mapping": [{"source": "a", "target": "b"}] * count}
    with pytest.raises(ValidationError):
        Simile.model_validate(data)


@pytest.mark.parametrize("field", ["breaks_down", "takeaway", "hook", "source_world"])
def test_required_text_cannot_be_blank(field):
    with pytest.raises(ValidationError):
        Simile.model_validate(VALID | {field: "  "})


def test_unknown_genre_rejected():
    with pytest.raises(ValidationError):
        Simile.model_validate(VALID | {"genre": "romance"})


@pytest.mark.parametrize(
    ("genre", "look"),
    [
        (Genre.PLAIN, Look.PLAIN),
        (Genre.NOIR, Look.NOIR),
        (Genre.FABLE, Look.FABLE),
        (Genre.HEIST, Look.HEIST),
        (Genre.EXPEDITION, Look.EXPEDITION),
    ],
)
def test_genre_default_look(genre, look):
    assert genre.default_look is look


def test_simile_is_immutable():
    simile = Simile.model_validate(VALID)
    with pytest.raises(ValidationError):
        simile.concept = "other"  # ty: ignore[invalid-assignment]


@pytest.mark.parametrize(
    ("field", "limit"),
    [("hook", 15), ("simile", 20), ("breaks_down", 25), ("takeaway", 12)],
)
def test_word_budget_enforced(field, limit):
    Simile.model_validate(VALID | {field: "word " * limit})
    with pytest.raises(ValidationError, match="words"):
        Simile.model_validate(VALID | {field: "word " * (limit + 1)})


@pytest.mark.parametrize(
    ("field", "limit"), [("source", 4), ("target", 4), ("detail", 12)]
)
def test_mapping_word_budget_enforced(field, limit):
    row = {"source": "a", "target": "b", field: "word " * (limit + 1)}
    with pytest.raises(ValidationError, match="words"):
        Simile.model_validate(VALID | {"mapping": [row] * 3})


def test_sixteen_looks_and_every_genre_has_a_same_named_look():
    assert len(Look) == 16
    assert {g.value for g in Genre} <= {lk.value for lk in Look}

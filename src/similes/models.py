from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
OptionalText = Annotated[str, StringConstraints(strip_whitespace=True)]


def max_words(limit: int) -> AfterValidator:
    def check(text: str) -> str:
        if (count := len(text.split())) > limit:
            raise ValueError(f"{count} words, budget is {limit}")
        return text

    return AfterValidator(check)


def _known_lexer(name: str) -> str:
    try:
        get_lexer_by_name(name)
    except ClassNotFound as exc:
        raise ValueError(f"unknown code_lang '{name}'") from exc
    return name


class Lang(StrEnum):
    EN = "en"
    ES = "es"


class Look(StrEnum):
    PLAIN = "plain"
    NOIR = "noir"
    PAPER = "paper"
    BLUEPRINT = "blueprint"
    TERMINAL = "terminal"
    FABLE = "fable"
    HEIST = "heist"
    EXPEDITION = "expedition"
    CHALKBOARD = "chalkboard"
    NEWSPRINT = "newsprint"
    SWISS = "swiss"
    RISO = "riso"
    BAUHAUS = "bauhaus"
    NEON = "neon"
    BRUTALIST = "brutalist"
    BOTANICAL = "botanical"


class Genre(StrEnum):
    PLAIN = "plain"
    NOIR = "noir"
    FABLE = "fable"
    HEIST = "heist"
    EXPEDITION = "expedition"

    @property
    def default_look(self) -> Look:
        return Look(self.value)


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Mapping(Frozen):
    source: Annotated[Text, max_words(4)]
    target: Annotated[Text, max_words(4)]
    detail: Annotated[OptionalText, max_words(12)] = ""
    code: OptionalText = ""


class Simile(Frozen):
    """A concept explained through a simile, with the story beats to render it."""

    slug: Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
    concept: Text
    simile: Annotated[Text, max_words(20)]
    audience: Text
    aha: Text
    source_world: Text
    genre: Genre
    hook: Annotated[Text, max_words(15)]
    mapping: Annotated[list[Mapping], Field(min_length=3, max_length=5)]
    breaks_down: Annotated[Text, max_words(25)]
    takeaway: Annotated[Text, max_words(12)]
    lang: Lang = Lang.EN
    image: Path | None = None
    code_lang: Annotated[str, AfterValidator(_known_lexer)] = "python"
    tags: list[str] = []

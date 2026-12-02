"""Parse vocabulary files. Pure functions: no database, no HTTP.

TSV format, one card per line:  word<TAB>meaning — example sentence
The example part (after " — ") is optional. Blank lines and lines starting with # are ignored.
"""

from dataclasses import dataclass

from pydantic import ValidationError

from vocab_api.schemas import CardIn

EXAMPLE_SEPARATOR = " — "  # em dash surrounded by spaces


@dataclass(frozen=True)
class LineError:
    line: int
    message: str


@dataclass(frozen=True)
class ParseResult:
    cards: list[CardIn]
    errors: list[LineError]


def parse_tsv(text: str) -> ParseResult:
    cards: list[CardIn] = []
    errors: list[LineError] = []

    for number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if "\t" not in line:
            errors.append(LineError(number, "expected a tab between the word and its meaning"))
            continue

        word, rest = line.split("\t", 1)
        meaning, separator, example = rest.partition(EXAMPLE_SEPARATOR)
        try:
            cards.append(CardIn(word=word, meaning=meaning, example=example if separator else None))
        except ValidationError as error:
            errors.append(LineError(number, _describe(error)))

    return ParseResult(cards, errors)


def _describe(error: ValidationError) -> str:
    first = error.errors()[0]
    field = ".".join(str(part) for part in first["loc"])
    return f"{field}: {first['msg']}"

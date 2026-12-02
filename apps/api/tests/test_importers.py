"""Unit tests for the TSV parser: pure function, no database."""

from pathlib import Path

from vocab_api.importers import LineError, parse_tsv

SAMPLE_FILE = Path(__file__).parents[3] / "anki_vocabulaire_anglais.txt"


def test_parses_word_meaning_and_example() -> None:
    result = parse_tsv("reliable\tfiable — I need a reliable car.")

    assert result.errors == []
    [card] = result.cards
    assert card.word == "reliable"
    assert card.meaning == "fiable"
    assert card.example == "I need a reliable car."


def test_line_without_example() -> None:
    [card] = parse_tsv("harsh\tdur, sévère").cards

    assert card.meaning == "dur, sévère"
    assert card.example is None


def test_ignores_blank_lines_and_comments() -> None:
    text = "#separator:tab\n\nharsh\tdur\n   \n# a comment\nfade\ts'estomper\n"

    result = parse_tsv(text)

    assert [card.word for card in result.cards] == ["harsh", "fade"]
    assert result.errors == []


def test_line_without_tab_is_reported_with_its_number() -> None:
    result = parse_tsv("harsh\tdur\nno tab here\nfade\ts'estomper")

    assert result.errors == [
        LineError(line=2, message="expected a tab between the word and its meaning")
    ]


def test_line_with_empty_meaning_is_reported() -> None:
    result = parse_tsv("harsh\t   ")

    assert len(result.errors) == 1
    assert result.errors[0].line == 1
    assert "meaning" in result.errors[0].message


def test_handles_windows_line_endings() -> None:
    result = parse_tsv("harsh\tdur\r\nfade\ts'estomper\r\n")

    assert [card.meaning for card in result.cards] == ["dur", "s'estomper"]


def test_parses_the_sample_file() -> None:
    result = parse_tsv(SAMPLE_FILE.read_text(encoding="utf-8"))

    assert result.errors == []
    assert len(result.cards) == 24
    assert result.cards[0].word == "reliable"
    assert result.cards[5].word == "cope with"
    assert result.cards[5].meaning == "faire face à, s'en sortir"
    assert result.cards[5].example == "How do you cope with so much stress at work?"

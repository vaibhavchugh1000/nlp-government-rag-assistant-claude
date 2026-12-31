"""Unit tests for cleaner.clean_records."""
from src.ingestion.preparation.cleaner import clean_records


def test_spaces_and_tabs_are_collapsed():
    [record] = clean_records([{"text": "a   b\t\tc", "page_number": 3}])
    assert record["text"] == "a b c"
    assert record["page_number"] == 3, "metadata must be kept"


def test_blank_lines_are_reduced_to_one_empty_line():
    [record] = clean_records([{"text": "line one\n\n\n\nline two"}])
    assert record["text"] == "line one\n\nline two"


def test_records_with_only_whitespace_are_dropped():
    assert clean_records([{"text": "  \n\t "}]) == []


def test_input_records_are_not_changed():
    original = {"text": "  padded  "}
    clean_records([original])
    assert original["text"] == "  padded  "

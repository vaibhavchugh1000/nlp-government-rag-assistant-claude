"""Unit tests for chunker.chunk_records (architecture document: UT-01 to UT-03)."""
import pytest

from src.ingestion.preparation.chunker import chunk_records


def make_record(text, document_id="doc_abc123", **extra):
    return {"text": text, "document_id": document_id, **extra}


def test_ut01_no_chunk_is_longer_than_the_limit():
    chunks = chunk_records([make_record("a" * 3500)])
    assert chunks, "expected at least one chunk"
    assert all(len(c["text"]) <= 1000 for c in chunks)


def test_short_text_gives_one_chunk():
    chunks = chunk_records([make_record("Short text.")])
    assert [c["text"] for c in chunks] == ["Short text."]


def test_empty_text_gives_no_chunks():
    assert chunk_records([make_record("")]) == []


def test_ut03_chunk_ids_are_unique_and_metadata_is_copied():
    records = [make_record("x" * 2500, page_number=1), make_record("y" * 2500, page_number=2)]
    chunks = chunk_records(records)
    ids = [c["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids))
    assert all(c["chunk_id"].startswith("doc_abc123_chunk_") for c in chunks)
    assert {c["page_number"] for c in chunks} == {1, 2}


def test_consecutive_chunks_overlap_by_150_characters():
    text = "".join(chr(65 + i % 26) for i in range(2000))
    first, second = chunk_records([make_record(text)])[:2]
    assert first["text"][-150:] == second["text"][:150]


@pytest.mark.xfail(strict=True, reason="Known bug UT-02: a text of exactly 1000 characters "
                   "gives a second chunk that only repeats the last 150 characters")
def test_ut02_text_of_exactly_chunk_size_gives_one_chunk():
    assert len(chunk_records([make_record("a" * 1000)])) == 1

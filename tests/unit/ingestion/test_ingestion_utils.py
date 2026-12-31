"""Unit tests for ingestion_utils (architecture document: UT-07)."""
import hashlib

import pytest

from src.ingestion.preparation.ingestion_utils import sha256_file, stable_document_id


def test_sha256_matches_hashlib(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_bytes(b"government document")
    assert sha256_file(file, chunk_size=4) == hashlib.sha256(b"government document").hexdigest()


def test_sha256_rejects_zero_chunk_size(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_bytes(b"x")
    with pytest.raises(ValueError):
        sha256_file(file, chunk_size=0)


def test_document_id_ignores_folder_case_and_slash_direction():
    assert stable_document_id("C:/Data/Report.pdf") == stable_document_id("c:\\data\\Report.pdf")


def test_document_id_starts_with_file_stem():
    assert stable_document_id("data/documents/Report.pdf").startswith("Report_")


@pytest.mark.xfail(strict=True, reason="Known bug UT-07: the ID depends on the full folder "
                   "path, so moving the project changes every ID")
def test_ut07_document_id_survives_moving_the_folder():
    assert stable_document_id("C:/old/data/documents/a.pdf") == stable_document_id("D:/new/data/documents/a.pdf")

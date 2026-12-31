"""Unit tests for feedback_store (architecture document: UT-08, UT-09).

Every test uses a temporary database, so the real feedback.db is never touched.
"""
import sqlite3

import pytest

from src.feedback import feedback_store


@pytest.fixture
def db(tmp_path, monkeypatch):
    path = tmp_path / "test_feedback.db"
    monkeypatch.setattr(feedback_store, "DB_PATH", path)
    feedback_store.initialize_feedback_db()
    return path


def chunk(n, cited=False):
    return {"chunk_id": f"c{n}", "text": f"text {n}", "distance": float(n),
            "metadata": {"page_number": n}, "is_cited": cited}


def save(n_chunks=3):
    return feedback_store.save_interaction(
        question="What is PM-KISAN?", answer={"direct_answer": {"text": "A scheme."}},
        retrieved_chunks=[chunk(i, cited=(i == 0)) for i in range(n_chunks)], retrieval_top_k=10)


def rows(db, sql):
    with sqlite3.connect(db) as conn:
        return conn.execute(sql).fetchall()


def test_interaction_and_all_chunks_are_saved_in_rank_order(db):
    interaction_id = save(3)
    assert interaction_id > 0
    assert rows(db, "SELECT chunk_id, chunk_rank, is_cited FROM interaction_chunks ORDER BY chunk_rank") == [
        ("c0", 1, 1), ("c1", 2, 0), ("c2", 3, 0)]


def test_ut09_nothing_is_saved_if_one_chunk_is_invalid(db):
    bad = [chunk(0), {"chunk_id": None, "text": None}]
    with pytest.raises(Exception):
        feedback_store.save_interaction("q", {"a": 1}, bad, 10)
    assert rows(db, "SELECT COUNT(*) FROM interactions") == [(0,)]


def test_ut08_feedback_comment_is_cut_to_1000_characters(db):
    interaction_id = save()
    feedback_store.save_feedback(interaction_id, False, "x" * 1500)
    [(comment,)] = rows(db, "SELECT comment FROM feedback")
    assert len(comment) == 1000


def test_ut08_second_rating_for_same_answer_is_refused(db):
    interaction_id = save()
    feedback_store.save_feedback(interaction_id, True)
    with pytest.raises(ValueError):
        feedback_store.save_feedback(interaction_id, False)


def test_ut08_rating_for_unknown_answer_is_refused(db):
    with pytest.raises(ValueError):
        feedback_store.save_feedback(9999, True)

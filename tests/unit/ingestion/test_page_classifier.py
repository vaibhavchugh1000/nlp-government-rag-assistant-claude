"""Unit tests for page_classifier.classify_page (architecture document: UT-05, UT-06)."""
import pytest

from src.ingestion.digitization.page_classifier import classify_page


def info(text=False, image=False, drawings=0):
    return {"text_present": text, "image_present": image,
            "image_count": int(image), "drawing_count": drawings}


@pytest.mark.parametrize("page, expected", [
    (info(text=True), "text"),
    (info(image=True), "image"),
    (info(text=True, image=True), "complex"),
    (info(text=True, drawings=100), "complex"),
    (info(text=True, drawings=99), "text"),
])
def test_ut05_page_types(page, expected):
    assert classify_page(page) == expected


@pytest.mark.xfail(strict=True, reason="Known bug UT-06: a blank page is classified as "
                   "complex and sent to the paid vision model")
def test_ut06_blank_page_is_not_sent_to_vision():
    assert classify_page(info()) != "complex"

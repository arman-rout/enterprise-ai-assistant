import pytest

from rag.ingestion import extract_text, split_text


def test_split_overlaps():
    chunks = split_text(" ".join(str(i) for i in range(200)), size=100, overlap=20)
    assert len(chunks) == 3
    assert chunks[1].startswith("80 ")


def test_unsupported_type():
    with pytest.raises(ValueError):
        extract_text("virus.exe", b"x")


def test_bad_overlap():
    with pytest.raises(ValueError):
        split_text("a b c", size=10, overlap=10)

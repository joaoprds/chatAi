from pathlib import Path

import pytest

from labs.documents.ingest import DocumentStore


SAMPLE = Path(__file__).resolve().parents[1] / "labs" / "documents" / "politica.json"


def test_sample_preserves_provenance_and_skips_duplicate():
    store = DocumentStore()
    assert store.ingest(1, SAMPLE)
    assert not store.ingest(1, SAMPLE)
    chunks = store.chunks(1, SAMPLE.name)
    assert [(c.page, c.paragraph) for c in chunks] == [(1, 1), (1, 2), (2, 1), (2, 2)]
    assert "15 dias" in chunks[2].text
    assert chunks[2].source == SAMPLE.name
    assert len({c.digest for c in chunks}) == 1


def test_replacement_is_scoped_to_company(tmp_path):
    path = tmp_path / SAMPLE.name
    store = DocumentStore()
    store.ingest(1, SAMPLE)
    assert not store.chunks(2, SAMPLE.name)
    assert store.ingest(2, SAMPLE)
    path.write_text('{"pages":["30 dias"]}', encoding="utf-8")
    assert store.ingest(2, path)
    new, = store.chunks(2, SAMPLE.name)
    old = store.chunks(1, SAMPLE.name)[2]
    assert new.company_id == 2 and new.text == "30 dias"
    assert old.company_id == 1 and "15 dias" in old.text
    assert old.digest != new.digest


@pytest.mark.parametrize("raw", [
    b"invalid", b'{"pages":[]}', b'{"pages":["ok","  "]}',
    b'{"pages":["ok"], "company_id":2}',
])
def test_invalid_document_keeps_previous_copy(tmp_path, raw):
    store = DocumentStore()
    store.ingest(1, SAMPLE)
    old = store.chunks(1, SAMPLE.name)
    path = tmp_path / SAMPLE.name
    path.write_bytes(raw)
    with pytest.raises(ValueError):
        store.ingest(1, path)
    assert store.chunks(1, SAMPLE.name) == old

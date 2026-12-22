from concurrent.futures import ThreadPoolExecutor, TimeoutError

import pytest
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import Company, Document, DocumentChunk
from app.services.document_service import DocumentService

KEY = "politica-trocas"
V15 = b'{"pages":["Trocas","Prazo: 15 dias\\n\\nPor e-mail"]}'
V30 = b'{"pages":["Trocas","Prazo: 30 dias"]}'


def texts(version):
    return [(c.page, c.paragraph, c.text) for c in version.chunks]


def test_update_keeps_history_and_ignores_new_filename(inventory):
    service = DocumentService(inventory)
    first, created = service.ingest(1, KEY, "politica.json", V15)
    assert created and first.number == 1
    same, created = service.ingest(1, KEY, "outro-nome.json", V15)
    assert not created and same.id == first.id
    second, created = service.ingest(1, KEY, "politica_final.json", V30)
    assert created and second.number == 2
    inventory.commit()
    inventory.expire_all()

    assert texts(service.get_version(1, KEY)) == [(1, 1, "Trocas"), (2, 1, "Prazo: 30 dias")]
    old = service.get_version(1, KEY, number=1)
    assert old.source == "politica.json"
    assert texts(old) == [
        (1, 1, "Trocas"), (2, 1, "Prazo: 15 dias"), (2, 2, "Por e-mail"),
    ]


def test_returning_to_old_content_creates_a_version(inventory):
    service = DocumentService(inventory)
    numbers = [service.ingest(1, KEY, "p.json", raw)[0].number for raw in (V15, V30, V15)]
    assert numbers == [1, 2, 3]


def test_same_key_is_isolated_by_company(inventory):
    service = DocumentService(inventory)
    service.ingest(1, KEY, "p.json", V15)
    assert service.get_version(2, KEY) is None
    service.ingest(2, KEY, "p.json", V30)
    assert service.get_version(1, KEY).number == service.get_version(2, KEY).number == 1
    assert "15 dias" in service.get_version(1, KEY).chunks[1].text
    assert "30 dias" in service.get_version(2, KEY).chunks[1].text


@pytest.mark.parametrize("key,raw", [
    (KEY, b"invalid"), (KEY, b'{"pages":[]}'), (KEY, b'{"pages":["a\\u0000b"]}'), (" ", V15),
])
def test_invalid_input_writes_nothing(inventory, key, raw):
    with pytest.raises(ValueError):
        DocumentService(inventory).ingest(1, key, "p.json", raw)
    assert inventory.scalar(select(func.count()).select_from(Document)) == 0


def test_delete_erases_history_only_for_that_company(inventory):
    service = DocumentService(inventory)
    for raw in (V15, V30):
        service.ingest(1, KEY, "p.json", raw)
    service.ingest(1, "outra-politica", "o.json", V15)
    service.ingest(2, KEY, "p.json", V15)

    assert service.delete(1, KEY)
    assert not service.delete(1, KEY)
    inventory.commit()

    assert service.get_version(1, KEY) is None
    assert service.get_version(1, KEY, number=1) is None
    assert len(service.get_version(1, "outra-politica").chunks) == 3
    assert len(service.get_version(2, KEY).chunks) == 3
    assert inventory.scalar(select(func.count()).select_from(DocumentChunk)) == 6
    assert service.ingest(1, KEY, "p.json", V30)[0].number == 1


def test_import_waits_for_open_deletion(postgres):
    """Uses committed data on two real connections, so it cleans up after itself."""
    company = 902

    def reimport():
        with Session(postgres) as db:
            version, created = DocumentService(db).ingest(company, KEY, "p.json", V15)
            db.commit()
            return version.number, created

    with Session(postgres) as setup:
        setup.add(Company(id=company, name="Exclusao", document="TEST-902"))
        setup.flush()
        DocumentService(setup).ingest(company, KEY, "p.json", V15)
        setup.commit()
    try:
        with ThreadPoolExecutor(1) as pool, Session(postgres) as deleting:
            assert DocumentService(deleting).delete(company, KEY)
            waiting = pool.submit(reimport)
            with pytest.raises(TimeoutError):
                waiting.result(timeout=1)
            deleting.commit()
            assert waiting.result(timeout=10) == (1, True)
    finally:
        with Session(postgres) as cleanup:
            DocumentService(cleanup).delete(company, KEY)
            cleanup.execute(delete(Company).where(Company.id == company))
            cleanup.commit()


@pytest.mark.parametrize("already_imported", [False, True])
def test_concurrent_imports_get_distinct_versions(postgres, already_imported):
    """Uses committed data on two real connections, so it cleans up after itself."""
    company = 901

    def import_second():
        with Session(postgres) as db:
            version, _ = DocumentService(db).ingest(company, KEY, "b.json", V30)
            db.commit()
            return version.number

    with Session(postgres) as setup:
        setup.add(Company(id=company, name="Concorrente", document="TEST-901"))
        setup.flush()
        if already_imported:
            DocumentService(setup).ingest(company, KEY, "base.json", V30)
        setup.commit()
    expected = 2 if already_imported else 1
    try:
        with ThreadPoolExecutor(1) as pool, Session(postgres) as first:
            version, _ = DocumentService(first).ingest(company, KEY, "a.json", V15)
            assert version.number == expected
            waiting = pool.submit(import_second)
            with pytest.raises(TimeoutError):
                waiting.result(timeout=1)  # Blocked while the first import is open.
            first.commit()
            assert waiting.result(timeout=10) == expected + 1
        with Session(postgres) as reader:
            assert "15 dias" in DocumentService(reader).get_version(company, KEY, expected).chunks[1].text
    finally:
        with Session(postgres) as cleanup:
            DocumentService(cleanup).delete(company, KEY)
            cleanup.execute(delete(Company).where(Company.id == company))
            cleanup.commit()

"""D7: only small text files get in, and what gets in becomes chunks that belong to one customer."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from docsdesk.ingest import UploadRejected, chunk_text, ingest_document, validate_upload
from docsdesk.models import Chunk, Document

from .conftest import HARBOR_DOC


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("run.exe", b"hello"),
        ("notes.pdf", b"hello"),
        ("noext", b"hello"),
        ("big.txt", b"a" * 101),
        ("bin.txt", b"abc\x00def"),
        ("latin.txt", "caf\xe9".encode("latin-1")),
        ("empty.md", b"   \n\n"),
    ],
)
def test_bad_uploads_are_refused(name, data):
    with pytest.raises(UploadRejected):
        validate_upload(name, data, max_bytes=100)


def test_a_good_upload_is_decoded():
    assert validate_upload("faq.MD", b"Hello there", max_bytes=100) == "Hello there"


def test_chunks_follow_paragraphs_and_long_paragraphs_overlap():
    assert chunk_text("One short one.\n\nTwo short one.", 10, 2) == ["One short one.", "Two short one."]
    long = " ".join(f"w{i}" for i in range(25))
    pieces = chunk_text(long, 10, 3)
    assert [len(p.split()) for p in pieces] == [10, 10, 10, 4]
    assert pieces[0].split()[-3:] == pieces[1].split()[:3]
    assert " ".join(pieces[-1].split()[3:]).endswith("w24")


def test_chunking_always_terminates_even_with_a_silly_overlap():
    assert chunk_text("a b c d e", 2, 5)


def test_ingest_makes_a_document_with_customer_owned_chunks(db, harbor):
    doc = ingest_document(harbor, "Another file", "../../etc/faq.md", HARBOR_DOC.encode())
    assert doc.source_name == "faq.md", "only the base name is kept"
    assert Chunk.objects.for_customer(harbor).filter(document=doc).count() == 4
    assert all(c.customer_id == harbor.id for c in doc.chunks.all())


def test_too_many_chunks_is_refused_and_nothing_is_saved(harbor, settings):
    settings.DOC_MAX_CHUNKS = 2
    before = Document.objects.for_customer(harbor).count()
    with pytest.raises(UploadRejected):
        ingest_document(harbor, "t", "x.txt", HARBOR_DOC.encode())
    assert Document.objects.for_customer(harbor).count() == before


def test_upload_endpoint_needs_login_and_a_membership(client, harbor, pine, staff_of_harbor):
    body = {"customer": harbor.public_key, "file": SimpleUploadedFile("a.txt", b"Open daily.")}
    assert client.post("/api/documents/", body).status_code == 401
    client.force_login(staff_of_harbor)
    body = {"customer": harbor.public_key, "title": "Hours", "file": SimpleUploadedFile("a.txt", b"Open daily.")}
    done = client.post("/api/documents/", body)
    assert done.status_code == 201 and done.json()["chunks"] == 1
    other = {"customer": pine.public_key, "file": SimpleUploadedFile("a.txt", b"Open daily.")}
    assert client.post("/api/documents/", other).status_code == 404, (
        "a customer that is not yours looks like a missing one"
    )
    assert Document.objects.for_customer(pine).count() == 1


def test_upload_endpoint_refuses_a_bad_file_with_a_safe_message(client, harbor, staff_of_harbor):
    client.force_login(staff_of_harbor)
    body = {"customer": harbor.public_key, "file": SimpleUploadedFile("evil.exe", b"MZ")}
    done = client.post("/api/documents/", body)
    assert done.status_code == 400 and "MZ" not in done.json()["error"]
    assert client.get("/api/documents/").status_code == 405

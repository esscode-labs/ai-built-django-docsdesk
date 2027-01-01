"""Files in, searchable chunks out. Only small text files are accepted and the file itself is never stored."""

from pathlib import PurePosixPath

from django.conf import settings
from django.db import transaction

from .guard import injection_signals
from .models import Chunk, Document

ALLOWED_SUFFIXES = {".txt", ".md"}


class UploadRejected(ValueError):
    """The message is safe to show to the uploader: it never repeats the file's content."""


def validate_upload(name: str, data: bytes, max_bytes: int) -> str:
    """Return the decoded text, or raise UploadRejected. Checks the name, the size and the bytes, in that order."""
    base = PurePosixPath(name.replace("\\", "/")).name
    if PurePosixPath(base).suffix.lower() not in ALLOWED_SUFFIXES:
        raise UploadRejected("Only .txt and .md files are accepted.")
    if len(data) > max_bytes:
        raise UploadRejected(f"The file is larger than {max_bytes} bytes.")
    if b"\x00" in data:
        raise UploadRejected("The file looks binary.")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise UploadRejected("The file is not valid UTF-8 text.") from None
    if not text.strip():
        raise UploadRejected("The file is empty.")
    return text


def chunk_text(text: str, max_words: int, overlap: int) -> list[str]:
    """One chunk per paragraph; a long paragraph is cut into windows of max_words that share `overlap` words."""
    chunks = []
    for paragraph in (p.strip() for p in text.replace("\r\n", "\n").split("\n\n")):
        words = paragraph.split()
        if not words:
            continue
        step = max(1, max_words - overlap)
        for start in range(0, len(words), step):
            chunks.append(" ".join(words[start : start + max_words]))
            if start + max_words >= len(words):
                break
    return chunks


def base_name(name: str) -> str:
    return PurePosixPath(name.replace("\\", "/")).name[:200] or "upload.txt"


@transaction.atomic
def ingest_document(customer, title: str, name: str, data: bytes) -> Document:
    text = validate_upload(name, data, settings.DOC_MAX_BYTES)
    pieces = chunk_text(text, settings.CHUNK_MAX_WORDS, settings.CHUNK_OVERLAP_WORDS)
    if len(pieces) > settings.DOC_MAX_CHUNKS:
        raise UploadRejected(f"The file makes more than {settings.DOC_MAX_CHUNKS} chunks.")
    signals = injection_signals(text)  # a file that looks like orders to a model waits for a human; it is not searched
    document = Document.objects.create(
        customer=customer,
        title=title.strip()[:200] or base_name(name),
        source_name=base_name(name),
        status=Document.REVIEW if signals else Document.READY,
        review_note=", ".join(signals),
    )
    Chunk.objects.bulk_create(
        [Chunk(customer=customer, document=document, ordinal=i, text=piece) for i, piece in enumerate(pieces)]
    )
    return document

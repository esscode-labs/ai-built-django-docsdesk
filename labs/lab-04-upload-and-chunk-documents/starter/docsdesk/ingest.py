"""Files in, searchable chunks out. Only small text files are accepted and the file itself is never stored."""

from pathlib import PurePosixPath

from django.conf import settings
from django.db import transaction

from .models import Chunk, Document

ALLOWED_SUFFIXES = {".txt", ".md"}


class UploadRejected(ValueError):
    """The message is safe to show to the uploader: it never repeats the file's content."""


def validate_upload(name: str, data: bytes, max_bytes: int) -> str:
    """TODO (lab 4): refuse a wrong suffix, a file over max_bytes, a NUL byte, bad UTF-8 and empty text (UploadRejected)."""
    return data.decode("utf-8", errors="replace")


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
    document = Document.objects.create(
        customer=customer, title=title.strip()[:200] or base_name(name), source_name=base_name(name)
    )
    Chunk.objects.bulk_create(
        [Chunk(customer=customer, document=document, ordinal=i, text=piece) for i, piece in enumerate(pieces)]
    )
    return document

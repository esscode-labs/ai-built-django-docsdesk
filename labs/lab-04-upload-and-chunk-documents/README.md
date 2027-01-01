# Lab 4: refuse the bad upload

Lesson 4. Time: up to 8 minutes. Offline; SQLite in memory.

Start: `python tools/checkout_lesson.py 4 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_ingest.py`. Executables, binary files and huge files get in.
2. In `docsdesk/ingest.py`, write `validate_upload`: suffix, size, a NUL byte, UTF-8, empty text, each raising `UploadRejected` with a message that never repeats the file's content.
3. Run the tests again, then from the playground root: `python -m checks lab-04`.

Files: `docsdesk/ingest.py`.
Optional: add D9 (duplicate uploads) as a test first, then the code.

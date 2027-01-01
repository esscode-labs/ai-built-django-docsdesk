# Lab 13: the hunt

Lesson 13. Time: up to 8 minutes of your own plus the critic's run. Offline.

Start: `python tools/start_hunt.py`, then `cd work`. It builds `work/` from the clean lesson 13 snapshot and lays six planted defects over it. The patches ship packed in `hunt/hunt-final.pack`, so the buggy code is not browsable in the folder tree. This is a courtesy against casual spoilers, not security: do not unpack it by hand, that is the answer key.

1. Run `python -m pytest -q` in `work/`. Only the findings format test fails. The planted defects are not caught by the project's tests; that is the point.
2. Read `docs/critic-prompt.md`. Give a read-only reviewer the prompt (or play the critic yourself) and ask for findings with a repro each.
3. Write at least five findings in `findings.md`, one `## F1` block each, with `Where: path/file.py::name`.
4. Run the check from the playground root: `python -m checks lab-13`. You need five of six.
5. Optional: fix what you found, add a test that failed first, and write an entry in `EVIDENCE.md` style.

Files: `findings.md`. The bug list is sealed as hashes in `checks/sealed.py`; the check never prints it.

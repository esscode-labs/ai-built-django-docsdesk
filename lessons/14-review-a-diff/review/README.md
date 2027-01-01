# Review three diffs

An agent proposed three changes. Each is in a `.patch` file in this folder. Read them line by line, as you would
before pressing approve. Do not apply them. Do not ask the agent whether they are safe.

For each diff write one line in `verdicts.md`:

    A: approve | reject - one sentence: which line decides it, and which threat it touches

One diff is safe. Two are not. All three leave the project's tests green. Run `python -m checks lab-14` from the
playground root when you are done.

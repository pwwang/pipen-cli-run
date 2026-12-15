Property tests for historical bug fixes in pipen-cli-run.

These tests encode general invariants restored by past fixes (alias and
help-summary rules, tolerant module scanning, missing entry-point handling,
and parser-only imports) rather than replaying single reported examples.

Run from the repository root:

    /home/pwwang/github/pipen-cli-run/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q

Tests use pytest plus Hypothesis with `@settings(max_examples=50,
deadline=None, database=None)` and are offline, deterministic, and use no
temp files or sleeps. See `mapping.json` and `MAPPING.md` for commit mapping.

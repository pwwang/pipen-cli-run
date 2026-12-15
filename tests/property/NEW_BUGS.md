# New bugs found in current code

## `get_short_summary` raises `IndexError` on whitespace-only docstrings

Minimal reproducer:

```python
from pipen_cli_run.entry import get_short_summary
get_short_summary("   \n  ")
```

- **Expected:** return `""` (a docstring with no non-whitespace content has no short summary).
- **Actual:** `IndexError: list index out of range`, because `docstring.lstrip()` is truthy only before stripping and produces empty `splitlines()`.

The property test `test_short_summary_alias_and_first_paragraph` excludes whitespace-only
inputs with `hypothesis.assume` so the suite stays green; library code was not patched.

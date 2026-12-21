# Implicit invariants — `pipen-cli-run`

Scope: `pipen-cli-run` CLI entry point for processes/pipelines.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `get_short_summary` returns 'Alias for `<procname>`' when the attribute name differs from `proc.name`, otherwise joins the first docstring paragraph until a blank line, and returns `''` for a missing or whitespace-only docstring | `pipen_cli_run/entry.py:20-37` | counterexample found | No | Argument: alias check first (26-27); `if not docstring: return ''` (29-30); `lines = docstring.lstrip().splitlines(); short_summary = lines[0]` (31-32). For a whitespace-only docstring, `lstrip()` is empty so `splitlines()` is `[]` and `lines[0]` raises `IndexError` instead of returning `''`. Minimized `xfail` test `test_short_summary_whitespace_only_doc`. Passing hypothesis test `test_short_summary_property` covers non-blank docstrings (100 examples). |
| INV-2 | Sub-parser initialization is one-shot per parser; re-entry does not duplicate subparsers | `pipen_cli_run/entry.py:63-96` | proven | No | Argument: both `_subparser_pre_parse` and `_subsubparser_pre_parse` begin with `if parser._subparsers_action: return` (70-71,94-95) before creating subparsers (73-77,116-120). Argued from code; no direct test. |
| INV-3 | Entry-point modules are loaded lazily (only when their namespace is selected) | `pipen_cli_run/entry.py:54-59, 110-113, 179-182` | argued-only | YES — import-time cost optimization relies on EntryPoint objects not being loaded during parser construction | Argument: constructor stores `epoint` objects (54-59) and calls `epoint.load()` for help text in subparser parsing (83) even before selection — note the help path does load the module! `_subsubparser_pre_parse` caches the loaded module (110-113); `exec_command` loads if still an EntryPoint (179-182). Flagged argued-only because help generation loads entry points eagerly at subparser setup (83). |
| INV-4 | A selected object is treated as a pipeline iff it subclasses `ProcGroup` and is neither `ProcGroup` nor `ArgsProcGroup`; otherwise it is used as a single start process | `pipen_cli_run/entry.py:126-130, 147, 186-195` | proven | No | Argument: identical predicate used when registering parser entries (126-130) and executing (186-190); `ProcGroup`/`ArgsProcGroup` are excluded so alias base classes are not exposed as runs. Argued from code. |

## Details
### INV-1
- Invariant: `get_short_summary` returns 'Alias for `<procname>`' when the attribute name differs from `proc.name`, otherwise joins the first docstring paragraph until a blank line, and returns `''` for a missing or whitespace-only docstring
- Location: `pipen_cli_run/entry.py:20-37`
- Status: **counterexample found**
- Optimization relevance: No
- Evidence: Argument: alias check first (26-27); `if not docstring: return ''` (29-30); `lines = docstring.lstrip().splitlines(); short_summary = lines[0]` (31-32). For a whitespace-only docstring, `lstrip()` is empty so `splitlines()` is `[]` and `lines[0]` raises `IndexError` instead of returning `''`. Minimized `xfail` test `test_short_summary_whitespace_only_doc`. Passing hypothesis test `test_short_summary_property` covers non-blank docstrings (100 examples).

### INV-2
- Invariant: Sub-parser initialization is one-shot per parser; re-entry does not duplicate subparsers
- Location: `pipen_cli_run/entry.py:63-96`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: both `_subparser_pre_parse` and `_subsubparser_pre_parse` begin with `if parser._subparsers_action: return` (70-71,94-95) before creating subparsers (73-77,116-120). Argued from code; no direct test.

### INV-3
- Invariant: Entry-point modules are loaded lazily (only when their namespace is selected)
- Location: `pipen_cli_run/entry.py:54-59, 110-113, 179-182`
- Status: **argued-only**
- Optimization relevance: YES — import-time cost optimization relies on EntryPoint objects not being loaded during parser construction
- Evidence: Argument: constructor stores `epoint` objects (54-59) and calls `epoint.load()` for help text in subparser parsing (83) even before selection — note the help path does load the module! `_subsubparser_pre_parse` caches the loaded module (110-113); `exec_command` loads if still an EntryPoint (179-182). Flagged argued-only because help generation loads entry points eagerly at subparser setup (83).

### INV-4
- Invariant: A selected object is treated as a pipeline iff it subclasses `ProcGroup` and is neither `ProcGroup` nor `ArgsProcGroup`; otherwise it is used as a single start process
- Location: `pipen_cli_run/entry.py:126-130, 147, 186-195`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: identical predicate used when registering parser entries (126-130) and executing (186-190); `ProcGroup`/`ArgsProcGroup` are excluded so alias base classes are not exposed as runs. Argued from code.

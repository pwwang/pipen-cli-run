# Property-test mapping

- Repo: `pipen-cli-run`
- Branch: `property-tests`
- Base: `origin/master`
- Command: `/home/pwwang/github/pipen-cli-run/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 6

## Tests

### `tests/property/test_properties.py::test_short_summary_alias_and_first_paragraph`

- **Invariant:** Short summaries return an 'Alias for `procname`' message when varname and procname differ, otherwise the docstring's first paragraph with normalized whitespace.
- **Primary fix:** `a4c4e06a9dce0d244f9923d2db551e4a60aac49a`
- **Pre-fix commit:** `faa235a33348c0c0607f1df5fb9714c4d5dfda6c`
- **Expected pre-fix buggy behaviour:** The alias branch did not exist, so a differing varname produced a plain docstring summary instead of the alias marker (and whitespace-normalization behavior was not alias-aware).
- **Related commits:** `a4c4e06a9dce0d244f9923d2db551e4a60aac49a`

### `tests/property/test_properties.py::test_proc_alias_registered_under_attribute_name`

- **Invariant:** A Proc class exposed under a different module attribute name is registered under that attribute name with the help summary 'Alias for `procname`'.
- **Primary fix:** `a4c4e06a9dce0d244f9923d2db551e4a60aac49a`
- **Pre-fix commit:** `faa235a33348c0c0607f1df5fb9714c4d5dfda6c`
- **Expected pre-fix buggy behaviour:** Procs were registered under attrval.name rather than the module attribute name and their help used the docstring instead of the alias summary, so attribute aliases were mislabeled or unreachable.
- **Related commits:** `a4c4e06a9dce0d244f9923d2db551e4a60aac49a`

### `tests/property/test_properties.py::test_module_scanning_ignores_callables_without_annotations`

- **Invariant:** Scanning a namespace for Proc and ProcGroup classes tolerates arbitrary callables lacking __annotations__ and ignores non-process attributes.
- **Primary fix:** `b6399dec5b21a00054679030cdbe08487676169b`
- **Pre-fix commit:** `31fc17b13f9e406e9a74e459e48131716cb51f26`
- **Expected pre-fix buggy behaviour:** Module scanning accessed attrval.__annotations__ on every callable, raising AttributeError for callables that lack __annotations__ (such as builtins or functools.partial).
- **Related commits:** `b6399dec5b21a00054679030cdbe08487676169b`

### `tests/property/test_properties.py::test_proc_help_uses_docstring_short_summary`

- **Invariant:** Process help entries are populated with the docstring's first-paragraph short summary, trimmed and without later paragraphs.
- **Primary fix:** `1c154af5458ddf0c1979c673f73df9fbe9f28acd`
- **Pre-fix commit:** `935e0149da450fd893483e23773331904c598b92`
- **Expected pre-fix buggy behaviour:** The single-process help description was left unset, so process help output lacked the docstring description.
- **Related commits:** `1c154af5458ddf0c1979c673f73df9fbe9f28acd`

### `tests/property/test_properties.py::test_missing_entry_points_exits_with_message`

- **Invariant:** When no installed entry points match the pipen_cli_run group, running the command exits with status 1 and prints an explanatory message.
- **Primary fix:** `25c6ee3360f30304eb8e2760ed7dfc61ae1abdf2`
- **Pre-fix commit:** `900702c77735f8af03c99c13839b7fb193326c0c`
- **Expected pre-fix buggy behaviour:** With an empty entry_points mapping there was no guard, so running the command failed with an unhelpful missing-key/attribute error instead of exiting cleanly with status 1 and guidance.
- **Related commits:** `25c6ee3360f30304eb8e2760ed7dfc61ae1abdf2`

### `tests/property/test_properties.py::test_exec_command_does_not_require_pipen_args_install`

- **Invariant:** Executing a plugin command succeeds when pipen_args has no install attribute, forwarding CLI args and starting the requested object.
- **Primary fix:** `42a6d8e2ce1a5568dd8b8c5b2ed3ebcead832cc2`
- **Pre-fix commit:** `32beffe147e029d73c3fc4afba9891d6ae1df619`
- **Expected pre-fix buggy behaviour:** exec_command imported both parser and install from pipen_args, raising ImportError when pipen_args lacks the unused install helper.
- **Related commits:** `42a6d8e2ce1a5568dd8b8c5b2ed3ebcead832cc2`

## Commits

| SHA | Date | Module | Subject | Test / Reason |
| --- | --- | --- | --- | --- |
| `a4c4e06a9dce0d244f9923d2db551e4a60aac49a` | 2026-08-07 | `pipen_cli_run/entry.py` | fix: fix alias for procs in module | `tests/property/test_properties.py::test_proc_alias_registered_under_attribute_name` |
| `25c6ee3360f30304eb8e2760ed7dfc61ae1abdf2` | 2026-04-16 | `pipen_cli_run/entry.py` | fix: add error handling for missing entry points in PipenCliRunPlugin | `tests/property/test_properties.py::test_missing_entry_points_exits_with_message` |
| `32bdbef48fff11e664f1d625e23021c8064c9c68` | 2024-02-05 | `-` | test: fix tests for python3.11 (0.13.0) | tests only |
| `42a6d8e2ce1a5568dd8b8c5b2ed3ebcead832cc2` | 2023-04-16 | `pipen_cli_run/entry.py` | 🐛 Fix tests | `tests/property/test_properties.py::test_exec_command_does_not_require_pipen_args_install` |
| `e58af4ec1915e9d7bd3df308219dfe9af96d024d` | 2023-01-25 | `-` | ✅ Fix test with pytest-xdist ^3 | tests only |
| `b9a3f9fb113f22fd03ee0fc74f56932fb699812a` | 2023-01-25 | `pipen_cli_run/pipeline.py` | 🧹 Fix when Pipeline.defaults is None | module removed: pipen_cli_run/pipeline.py was deleted in commit 1162f2f when Pipeline was replaced by pipen_args.ProcGroup; no current code path exercises Pipeline.defaults |
| `b6399dec5b21a00054679030cdbe08487676169b` | 2022-01-12 | `pipen_cli_run/entry.py` | 🚑 Fix when scanning modules for pipelines | `tests/property/test_properties.py::test_module_scanning_ignores_callables_without_annotations` |
| `1c154af5458ddf0c1979c673f73df9fbe9f28acd` | 2021-10-21 | `pipen_cli_run/utils.py` | 🧹 Fix description not set for procs in help | `tests/property/test_properties.py::test_proc_help_uses_docstring_short_summary` |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- `get_short_summary` raises `IndexError` on whitespace-only docstrings

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_properties.py::test_short_summary_alias_and_first_paragraph` | `faa235a33348c0c0607f1df5fb9714c4d5dfda6c` | failed (assertion) at pre-fix | 1 failed in 1.06s |
| `tests/property/test_properties.py::test_proc_alias_registered_under_attribute_name` | `faa235a33348c0c0607f1df5fb9714c4d5dfda6c` | failed (assertion) at pre-fix | 1 failed in 1.06s |
| `tests/property/test_properties.py::test_module_scanning_ignores_callables_without_annotations` | `31fc17b13f9e406e9a74e459e48131716cb51f26` | errored at pre-fix | 1 error in 0.13s |
| `tests/property/test_properties.py::test_proc_help_uses_docstring_short_summary` | `935e0149da450fd893483e23773331904c598b92` | errored at pre-fix | 1 error in 0.12s |
| `tests/property/test_properties.py::test_missing_entry_points_exits_with_message` | `900702c77735f8af03c99c13839b7fb193326c0c` | failed (assertion) at pre-fix | 1 failed in 0.84s |
| `tests/property/test_properties.py::test_exec_command_does_not_require_pipen_args_install` | `32beffe147e029d73c3fc4afba9891d6ae1df619` | failed (assertion) at pre-fix | 1 failed in 1.18s |

Summary: 6 mapped tests; errored: 2, failed (assertion): 4.

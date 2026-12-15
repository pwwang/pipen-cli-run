"""Property tests for historical fixes in pipen-cli-run."""
from __future__ import annotations

import asyncio
import builtins
import functools
import math
import types
from types import SimpleNamespace

import hypothesis.strategies as st
import pipen_args
import pytest
from hypothesis import assume, given, settings
from pipen import Pipen, Proc, ProcGroup

import pipen_cli_run.entry as entry
from pipen_args import ProcGroup as ArgsProcGroup
from pipen_cli_run import PipenCliRunPlugin
from pipen_cli_run.entry import ENTRY_POINT_GROUP, get_short_summary


SETTINGS = settings(max_examples=50, deadline=None, database=None)


def _reference_summary(doc):
    if not doc:
        return ""
    lines = doc.lstrip().splitlines()
    summary = lines[0]
    for line in lines[1:]:
        if not line.strip():
            break
        summary += line.strip() + " "
    return summary.rstrip()


class FakeSubparsersAction:
    def __init__(self, parent):
        self.parent = parent
        self.calls = []
        self._name_parser_map = {}

    def add_parser(self, name, **kwargs):
        self.calls.append((name, kwargs))
        child = FakeParser(parent=self.parent)
        self._name_parser_map[name] = child
        for alias in kwargs.get("aliases", []):
            self._name_parser_map[alias] = child
        return child


class FakeParser:
    def __init__(self, parent=None):
        self.parent = parent
        self._subparsers_action = None
        self.arguments = []

    def add_subparsers(self, **kwargs):
        self._subparsers_action = FakeSubparsersAction(self)
        return self._subparsers_action

    def add_argument(self, *args, **kwargs):
        self.arguments.append((args, kwargs))
        return self


def _scan_module(nsmod_name, nsmod):
    parser = FakeParser()
    parser.parent = SimpleNamespace(
        _subparsers_action=SimpleNamespace(
            _name_parser_map={nsmod_name: parser}
        )
    )
    plugin = object.__new__(PipenCliRunPlugin)
    plugin.entry_points = {nsmod_name: nsmod}
    plugin._subsubparser_pre_parse(parser, [], SimpleNamespace())
    return parser._subparsers_action.calls


@SETTINGS
@given(
    doc=st.one_of(st.none(), st.text(max_size=80)),
    varname=st.one_of(st.none(), st.text(max_size=12)),
    procname=st.one_of(st.none(), st.text(max_size=12)),
)
def test_short_summary_alias_and_first_paragraph(doc, varname, procname):
    """Alias summaries take precedence; otherwise the first paragraph is used."""
    assume(not doc or bool(doc.lstrip()))
    result = get_short_summary(doc, varname, procname)
    if varname and procname and varname != procname:
        assert result == f"Alias for `{procname}`"
    else:
        expected = _reference_summary(doc)
        assert result == expected
        assert result == result.strip()
        assert "\n" not in result and "\r" not in result
    # Same names are never treated as an alias.
    if varname and procname and varname == procname:
        assert result == get_short_summary(doc)


@SETTINGS
@given(
    alias_token=st.text(
        alphabet="abcXYZ_-.é中", min_size=1, max_size=8
    ),
    proc_token=st.text(alphabet="abcXYZ_-.é中", min_size=1, max_size=8),
    doc=st.one_of(st.none(), st.text(max_size=60)),
)
def test_proc_alias_registered_under_attribute_name(alias_token, proc_token, doc):
    """A proc class exposed under another module attribute is listed as an alias."""
    assume(not doc or bool(doc.lstrip()))
    attrname = "alias_" + alias_token
    procname = "Proc_" + proc_token
    if attrname == procname:
        procname = procname + "_other"
    nsmod = types.ModuleType("fake_nsmod")
    names = {
        "input": "a",
        "name": procname,
        "__doc__": doc,
    }
    proc_cls = type("Proc_" + proc_token, (Proc,), names)
    proc_cls.name = procname
    setattr(nsmod, attrname, proc_cls)
    calls = dict(_scan_module("nsmod", nsmod))
    names_registered = [name for name, _ in calls.items()]
    assert attrname in names_registered
    assert procname not in names_registered or attrname == procname
    assert calls[attrname]["help"] == f"Alias for `{procname}`"


@SETTINGS
@given(
    junk_values=st.lists(
        st.one_of(
            st.integers(), st.text(max_size=10), st.booleans(), st.none()
        ),
        max_size=5,
    ),
    doc=st.one_of(st.none(), st.text(max_size=60)),
)
def test_module_scanning_ignores_callables_without_annotations(
    junk_values, doc
):
    """Scanning a namespace tolerates arbitrary callables lacking __annotations__."""
    assume(not doc or bool(doc.lstrip()))
    nsmod = types.ModuleType("scan_nsmod")
    # Callables without __annotations__ (historical crash triggers).
    for idx, junk in enumerate(
        [
            len,
            print,
            functools.partial,
            math.sin,
            lambda x: x,
            str.join,
            object,
        ]
    ):
        setattr(nsmod, f"junk_callable_{idx}", junk)
    for idx, value in enumerate(junk_values):
        setattr(nsmod, f"junk_value_{idx}", value)
    proc_cls = type(
        "ScanProc", (Proc,), {"input": "a", "name": "ScanProc", "__doc__": doc}
    )
    setattr(nsmod, "ScanProc", proc_cls)
    calls = _scan_module("scan_nsmod", nsmod)
    registered = {name for name, _ in calls}
    assert "ScanProc" in registered
    assert not any(name.startswith("junk_") for name in registered)
    assert dict(calls)["ScanProc"]["help"] == get_short_summary(
        doc, "ScanProc", "ScanProc"
    )


@SETTINGS
@given(
    lines=st.lists(
        st.text(alphabet="abc XYZ\t", max_size=20), min_size=1, max_size=5
    )
)
def test_proc_help_uses_docstring_short_summary(lines):
    """Process help descriptions are populated from the docstring short summary."""
    doc = "\n".join(lines)
    assume(bool(doc.lstrip()))
    nsmod = types.ModuleType("help_nsmod")
    proc_cls = type(
        "HelpProc",
        (Proc,),
        {"input": "a", "name": "HelpProc", "__doc__": doc},
    )
    setattr(nsmod, "HelpProc", proc_cls)
    calls = dict(_scan_module("help_nsmod", nsmod))
    assert "HelpProc" in calls
    help_text = calls["HelpProc"]["help"]
    assert help_text == _reference_summary(doc)
    assert help_text == help_text.strip()


class FakeEntryPoint:
    def __init__(self, group, name):
        self.group = group
        self.name = name


class FakeDistribution:
    def __init__(self, eps):
        self.entry_points = eps


@SETTINGS
@given(
    entries=st.lists(
        st.tuples(
            st.sampled_from(
                [
                    "",
                    "console_scripts",
                    "pipen_cli",
                    "PIPEN_CLI_RUN",
                    "pipen_cli_run ",
                    "pipen-cli-run",
                    "é",
                ]
            ),
            st.text(max_size=10),
        ),
        max_size=8,
    ),
    matching=st.one_of(st.none(), st.text(min_size=1, max_size=10)),
)
def test_missing_entry_points_exits_with_message(entries, matching):
    """Plugin init exits clearly when no matching entry points are installed."""
    parser = SimpleNamespace()
    subparser = SimpleNamespace()
    eps = [FakeEntryPoint(group, name) for group, name in entries]
    if matching is not None:
        eps.append(FakeEntryPoint(ENTRY_POINT_GROUP, matching))
    dists = [FakeDistribution(eps)]
    old = entry.importlib_metadata.distributions
    entry.importlib_metadata.distributions = lambda: dists
    try:
        plugin = PipenCliRunPlugin(parser, subparser)
        if matching is None:
            if plugin.entry_points:
                pytest.skip("environment unexpectedly exposes real entry points")
            args = SimpleNamespace(
                PROC_NAMESPACE="anything",
                PROCESS_OR_PIPELINE="anything",
                pipeline_args=[],
            )
            with pytest.raises(SystemExit) as exc:
                asyncio.run(plugin.exec_command(args))
            assert exc.value.code == 1
        else:
            assert matching in plugin.entry_points
            assert subparser.pre_parse == plugin._subparser_pre_parse
    finally:
        entry.importlib_metadata.distributions = old


@SETTINGS
@given(
    ns_base=st.from_regex(r"[a-z][a-z0-9_]{0,4}", fullmatch=True),
    use_dash=st.booleans(),
    pname=st.from_regex(r"[A-Z][A-Za-z0-9]{0,5}", fullmatch=True),
)
def test_exec_command_does_not_require_pipen_args_install(
    ns_base, use_dash, pname
):
    """Executing a command imports only the parser from pipen_args."""
    # Simulate a pipen_args version without the removed `install` helper.
    missing = object()
    old_install = getattr(pipen_args, "install", missing)
    if old_install is not missing:
        delattr(pipen_args, "install")
    old_pipen = entry.Pipen
    old_set_cli_args = pipen_args.parser.set_cli_args
    ns_key = ns_base.replace("-", "_")
    ns_arg = ns_base.replace("_", "-") if use_dash else ns_base
    args = SimpleNamespace(
        PROC_NAMESPACE=ns_arg,
        PROCESS_OR_PIPELINE=pname,
        pipeline_args=["--foo", "bar"],
    )

    class DummyProcLike:
        pass

    module = SimpleNamespace()
    setattr(module, pname, DummyProcLike)
    plugin = object.__new__(PipenCliRunPlugin)
    plugin.entry_points = {ns_key: module}

    recorded = {}

    class FakePipeline:
        def __init__(self, name, desc=""):
            self.name = name
            self.desc = desc
            self.start = None
            recorded["pipeline"] = self

        def set_start(self, proc):
            self.start = proc
            return self

        async def async_run(self):
            recorded["ran"] = True

    entry.Pipen = FakePipeline
    pipen_args.parser.set_cli_args = (
        lambda argv: recorded.setdefault("cli_args", argv)
    )
    try:
        asyncio.run(plugin.exec_command(args))
        assert recorded["ran"] is True
        assert recorded["pipeline"].start is DummyProcLike
        assert recorded["cli_args"] == ["--foo", "bar"]
    finally:
        entry.Pipen = old_pipen
        pipen_args.parser.set_cli_args = old_set_cli_args
        if old_install is not missing:
            pipen_args.install = old_install

import pytest
from hypothesis import assume, given, settings, strategies as st

from pipen_cli_run.entry import get_short_summary


@given(st.lists(st.text(alphabet="abc", min_size=1, max_size=6), min_size=1, max_size=3), st.text(alphabet="abc", max_size=4), st.text(alphabet="abc", max_size=4))
@settings(max_examples=100, deadline=None)
def test_short_summary_property(lines, varname, procname):
    doc = "\n".join(lines)
    assume(doc.strip())
    if varname and procname and varname != procname:
        assert get_short_summary(doc, varname, procname) == f"Alias for `{procname}`"
    else:
        out = get_short_summary(doc, varname, procname)
        assert isinstance(out, str)
        assert "\n" not in out


@pytest.mark.xfail(strict=True, reason=(
    "get_short_summary crashes with IndexError on a whitespace-only docstring: "
    "docstring.lstrip().splitlines() is empty and lines[0] is read unconditionally."
))
def test_short_summary_whitespace_only_doc():
    assert get_short_summary("   ") == ""

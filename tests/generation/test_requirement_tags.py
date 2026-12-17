import pytest

from myworkflow import ContractError
from myworkflow.generation.requirement_tags import render_requirement_tags


def test_requirement_tags_include_source_and_ignore_string_literals():
    sources = {
        "z.py": b"# FIXME[R-2]: avoid | in table\n",
        "a.py": b"text = '# TODO[unknown]: literal'\nrun()  # TODO[R-1]: follow up\n",
    }

    output = render_requirement_tags(sources, {"R-1", "R-2"})

    assert output.splitlines()[-2:] == [
        "| TODO | R-1 | follow up | a.py:2 |",
        "| FIXME | R-2 | avoid &#124; in table | z.py:1 |",
    ]


@pytest.mark.parametrize(
    ("comment", "message"),
    [
        (b"# TODO: missing ID", "expected TODO"),
        (b"# FIXME[R-1]: ", "expected TODO"),
        (b"# TODO[R-2]: follow up", "unknown requirement ID"),
    ],
)
def test_requirement_tags_reject_invalid_comments(comment, message):
    with pytest.raises(ContractError, match=f"app.py:1: {message}"):
        render_requirement_tags({"app.py": comment}, {"R-1"})

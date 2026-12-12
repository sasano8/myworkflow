"""Render independently declared requirements through the public API."""

from myworkflow import (
    Requirement,
    RequirementPriority as Priority,
    annotate,
    declaration,
    render_requirements,
)


def test_render_requirements_orders_priority_sections_and_escapes_table_cells():
    @annotate(Requirement("R-1", "Required | name", "First\nline", Priority.MUST))
    class Required:
        pass

    requirements = [
        Requirement("R-5", "Unassigned", "No priority"),
        Requirement("R-4", "Excluded", "Out of scope", Priority.WONT),
        Requirement("R-3", "Optional", "If possible", Priority.COULD),
        Requirement("R-2", "Recommended", "If feasible", Priority.SHOULD),
        declaration(Required),
    ]

    output = render_requirements(
        requirements, columns={"実装先 | ID": lambda spec: f"<{spec.id}>"}
    )
    headings = [line for line in output.splitlines() if line.startswith("## ")]
    assert headings == ["## Must", "## Should", "## Could", "## Won't", "## 未設定"]
    assert "| 要求ID | 名前 | 概要 | 実装先 &#124; ID |" in output
    assert "| R-1 | Required &#124; name | First<br>line | &lt;R-1&gt; |" in output


def test_render_requirements_default_columns_and_empty_input():
    spec = Requirement("R-1", "Example", "Example summary", Priority.SHOULD)
    assert render_requirements([spec]) == (
        "## Should\n\n"
        "| 要求ID | 名前 | 概要 |\n"
        "| --- | --- | --- |\n"
        "| R-1 | Example | Example summary |\n"
    )
    assert render_requirements([]) == ""

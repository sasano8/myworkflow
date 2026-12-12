"""Render requirement declarations as Markdown tables grouped by priority."""

from collections.abc import Callable, Iterable, Mapping

from myworkflow._internal.markdown import escape
from myworkflow.contracts.requirements import Requirement, group_requirements_by_priority


def render_requirements[T: Requirement](
    requirements: Iterable[T],
    *,
    columns: Mapping[str, Callable[[T], str]] | None = None,
) -> str:
    """Render level-two priority sections, with optional application columns."""
    columns = columns or {}
    headers = ("要求ID", "名前", "概要", *columns)
    header = "| " + " | ".join(map(escape, headers)) + " |"
    divider = "| " + " | ".join("---" for _ in headers) + " |"
    lines = []
    for priority, group in group_requirements_by_priority(requirements).items():
        lines.extend([f"## {priority or '未設定'}", "", header, divider])
        for requirement in group:
            cells = (
                requirement.id,
                requirement.name,
                requirement.summary,
                *(cell(requirement) for cell in columns.values()),
            )
            lines.append("| " + " | ".join(map(escape, cells)) + " |")
        lines.append("")
    return "\n".join(lines)

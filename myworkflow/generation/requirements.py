"""Render requirement declarations as Markdown tables grouped by priority."""

from collections.abc import Callable, Iterable, Mapping

from myworkflow._internal.markdown import escape
from myworkflow.contracts.errors import ContractError
from myworkflow.contracts.requirements import Requirement, group_requirements_by_priority


def render_requirements[T: Requirement](
    requirements: Iterable[T],
    *,
    columns: Mapping[str, Callable[[T], str]] | None = None,
) -> str:
    """Render priority sections, rejecting duplicate requirement IDs or headings."""
    columns = columns or {}
    headers = tuple(map(escape, ("要求ID", "名前", "概要", *columns)))
    labels = set()
    for heading in headers:
        label = heading.strip()
        if label in labels:
            raise ContractError(f"Duplicate requirement column heading: {label!r}")
        labels.add(label)

    groups = group_requirements_by_priority(requirements)
    ids = set()
    for group in groups.values():
        for requirement in group:
            if requirement.id in ids:
                raise ContractError(f"Duplicate requirement ID: {requirement.id!r}")
            ids.add(requirement.id)

    header = "| " + " | ".join(headers) + " |"
    divider = "| " + " | ".join("---" for _ in headers) + " |"
    lines = []
    for priority, group in groups.items():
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

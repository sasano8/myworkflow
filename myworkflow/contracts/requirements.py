"""Typed requirement declarations and their display order."""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

from myworkflow.contracts.errors import ContractError


class RequirementPriority(StrEnum):
    MUST = "Must"
    SHOULD = "Should"
    COULD = "Could"
    WONT = "Won't"


@dataclass(frozen=True)
class Requirement:
    id: str
    name: str
    summary: str
    priority: RequirementPriority | None = None

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id.strip():
            raise ContractError("Requirement IDs must be nonempty")
        if self.id != self.id.strip():
            raise ContractError(
                f"Requirement ID has leading or trailing whitespace: {self.id!r}"
            )
        for field, value in (("name", self.name), ("summary", self.summary)):
            if not isinstance(value, str) or not value.strip():
                raise ContractError(f"{self.id}: requirement {field} must be nonempty")
        if self.priority is not None and not isinstance(self.priority, RequirementPriority):
            raise ContractError(
                f"{self.id}: invalid requirement priority {self.priority!r}"
            )


def group_requirements_by_priority[T: Requirement](
    requirements: Iterable[T],
) -> dict[RequirementPriority | None, list[T]]:
    """Group declarations in priority order, with unassigned requirements last."""
    groups: dict[RequirementPriority | None, list[T]] = {
        priority: [] for priority in (*RequirementPriority, None)
    }
    for requirement in requirements:
        groups[requirement.priority].append(requirement)
    return {priority: group for priority, group in groups.items() if group}

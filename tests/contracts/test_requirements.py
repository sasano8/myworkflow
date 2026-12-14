"""Verify the public requirement declaration and grouping API."""

import pytest

from myworkflow import (
    Requirement,
    RequirementPriority,
    annotate,
    declaration,
    group_requirements_by_priority,
)
from myworkflow.contracts.errors import ContractError


def test_requirements_group_in_priority_order():
    @annotate(Requirement("R-1", "First", "Required", RequirementPriority.MUST))
    def first():
        pass

    unassigned = Requirement("R-2", "Second", "Unassigned")
    could = Requirement("R-3", "Third", "Optional", RequirementPriority.COULD)
    should = Requirement("R-4", "Fourth", "Recommended", RequirementPriority.SHOULD)
    wont = Requirement("R-5", "Fifth", "Excluded", RequirementPriority.WONT)
    must = declaration(first)
    groups = group_requirements_by_priority([unassigned, wont, could, should, must])

    assert list(groups.items()) == [
        (RequirementPriority.MUST, [must]),
        (RequirementPriority.SHOULD, [should]),
        (RequirementPriority.COULD, [could]),
        (RequirementPriority.WONT, [wont]),
        (None, [unassigned]),
    ]


def test_undefined_priority_is_rejected_at_declaration():
    with pytest.raises(ContractError, match="R-1: invalid requirement priority 'Urgent'"):
        Requirement("R-1", "First", "Required", priority="Urgent")


@pytest.mark.parametrize(
    ("name", "summary", "field"), [(None, "A summary", "name"), ("A name", 0, "summary")]
)
def test_invalid_requirement_text_is_rejected_at_declaration(name, summary, field):
    with pytest.raises(ContractError, match=f"R-1: requirement {field} must be nonempty"):
        Requirement("R-1", name, summary)


@pytest.mark.parametrize("identity", [" R-1", "R-1\t", "\u3000R-1\n"])
def test_requirement_id_rejects_surrounding_whitespace(identity):
    with pytest.raises(ContractError, match="Requirement ID has leading or trailing whitespace"):
        Requirement(identity, "First", "Required")

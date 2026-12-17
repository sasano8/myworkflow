"""Generate the requirement inventory and reject missing annotation references."""

from pathlib import Path

from myworkflow import ContractError, declaration, render_requirements

from myworkflow.generation.requirement_tags import render_requirement_tags

from . import requirements as r


def requirement_references(catalog, screens):
    annotated = {
        target
        for target in vars(r).values()
        if isinstance(declaration(target), r.WebRequirement)
    }
    if (
        len(set(r.REQUIREMENTS)) != len(r.REQUIREMENTS)
        or set(r.REQUIREMENTS) != annotated
    ):
        raise ContractError("Every annotated requirement must be registered once")
    specs = tuple(declaration(target) for target in r.REQUIREMENTS)
    ids = {spec.id for spec in specs}
    if not specs or len(ids) != len(specs):
        raise ContractError("Requirement IDs must be unique and nonempty")
    references = {}
    for screen in screens:
        for feature in screen.features:
            references.setdefault(feature.id, []).append(screen.id)
    for entity in catalog.entities:
        for identity in entity.extensions.get("requirements", ()):
            references.setdefault(identity, []).append(entity.id)
    if set(references) != ids:
        raise ContractError(
            f"Requirement references differ: missing={sorted(ids - set(references))}, unknown={sorted(set(references) - ids)}"
        )
    return references


def render_requirement_catalog(catalog, screens):
    references = requirement_references(catalog, screens)
    lines = [
        "# 要求カタログ",
        "",
        "requirements.pyのアノテーションから生成する。コードを正本とし、この表は直接編集しない。",
        "",
        "優先度ごとに一覧し、中心となる業務と周辺機能の区分を併記する。優先度が未設定の要件は「未設定」にまとめる。参照の存在は検査するが、意味の充足・実装・受入テストの合格を保証しない。",
        "",
    ]
    lines.append(
        render_requirements(
            (declaration(target) for target in r.REQUIREMENTS),
            columns={
                "区分": lambda spec: spec.scope.label,
                "対応先": lambda spec: "、".join(references[spec.id]),
            },
        )
    )
    source_root = Path(__file__).parent
    tags = render_requirement_tags(
        {path.name: path.read_bytes() for path in source_root.glob("*.py")},
        references.keys(),
    )
    if tags:
        lines.extend((tags, ""))
    lines.extend(
        [
            "[業務要件](requirements.md)・[画面一覧](screens.md)・[ワークフロー一覧](workflows.md)",
            "",
        ]
    )
    return "\n".join(lines)

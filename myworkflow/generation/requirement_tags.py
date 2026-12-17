"""Collect and render TODO/FIXME annotations from Python comments."""

from collections.abc import Collection, Mapping
from io import BytesIO
import re
import tokenize

from myworkflow._internal.markdown import escape
from myworkflow.contracts.errors import ContractError

_TAG_START = re.compile(r"^#\s*(TODO|FIXME)\b")
_TAG = re.compile(r"^#\s*(TODO|FIXME)\[([^\s\[\]]+)\]:[ \t]+(\S.*)$")


def render_requirement_tags(
    sources: Mapping[str, bytes], requirement_ids: Collection[str]
) -> str:
    """Render comments of the form TODO[ID]: description or FIXME[ID]: description."""
    lines = [
        "## コード上の課題タグ",
        "",
        "| 種別 | 要求ID | 内容 | 位置 |",
        "| --- | --- | --- | --- |",
    ]
    for path, source in sorted(sources.items()):
        for token in tokenize.tokenize(BytesIO(source).readline):
            if token.type != tokenize.COMMENT or not _TAG_START.match(token.string):
                continue
            location = f"{path}:{token.start[0]}"
            match = _TAG.fullmatch(token.string)
            if match is None:
                raise ContractError(f"{location}: expected TODO[ID]: text or FIXME[ID]: text")
            kind, identity, description = match.groups()
            if identity not in requirement_ids:
                raise ContractError(f"{location}: unknown requirement ID {identity!r}")
            cells = (kind, identity, description.rstrip(), location)
            lines.append("| " + " | ".join(map(escape, cells)) + " |")
    return "\n".join(lines) if len(lines) > 4 else ""

"""Run the README's shell commands in a fresh checkout directory."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]


def readme_shell_blocks(readme):
    blocks = []
    fence = ""
    for number, line in enumerate(readme.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + re.escape(fence) + fence[0] + r"*[ \t]*", line):
                blocks.append("\n".join(commands))
                fence = ""
            else:
                leading_spaces = len(line) - len(line.lstrip(" "))
                commands.append(line[min(indent, leading_spaces):])
            continue

        opening = re.fullmatch(r"( {0,3})(`{3,}|~{3,})(.*)", line)
        if opening:
            indentation, fence, language = opening.groups()
            indent = len(indentation)
            assert language.strip() == "sh", (
                f"README の {number} 行目のコードブロックには sh を指定してください"
            )
            commands = []
    assert not fence, "README に閉じていないコードブロックがあります"
    assert blocks, "README に sh コードブロックがありません"
    return blocks


@pytest.mark.parametrize("fence", ["```bash", "~~~python", "```"])
def test_readme_shell_blocks_reject_unsupported_fences(fence):
    with pytest.raises(AssertionError, match="sh を指定"):
        readme_shell_blocks(f"{fence}\nfalse\n{fence[:3]}\n")


def test_readme_shell_blocks_keep_document_order():
    assert readme_shell_blocks("```sh\nfirst\n```\n~~~~sh\nsecond\n~~~~~\n") == [
        "first",
        "second",
    ]


def test_readme_shell_blocks_remove_opening_indent():
    readme = "  ~~~sh\n  cat <<EOF\n line\n  EOF\n  ~~~\n"
    assert readme_shell_blocks(readme) == ["cat <<EOF\nline\nEOF"]


def test_readme_installs_and_confirms_purchase(tmp_path):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = readme_shell_blocks(readme)

    for name in ("README.md", "pyproject.toml"):
        shutil.copy2(ROOT / name, tmp_path)
    for name in ("examples", "myworkflow"):
        shutil.copytree(
            ROOT / name, tmp_path / name, ignore=shutil.ignore_patterns("__pycache__")
        )

    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PATH"] = os.pathsep.join((str(Path(sys.base_prefix) / "bin"), os.defpath))
    env["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    env["PIP_NO_INPUT"] = "1"
    env["PIP_REQUIRE_VIRTUALENV"] = "1"
    result = subprocess.run(
        ["sh", "-eu", "-c", "\n".join(blocks)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.splitlines()[-1:] == ["confirmed"], result.stdout

    installed = subprocess.run(
        [
            tmp_path / ".venv/bin/python",
            "-I",
            "-c",
            "from importlib.metadata import version\nimport myworkflow\nversion('myworkflow')",
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert installed.returncode == 0, installed.stdout + installed.stderr

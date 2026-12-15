"""Run the README's shell commands in a fresh checkout directory."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def test_readme_installs_and_confirms_purchase(tmp_path):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"^```sh[ \t]*\n(.*?)^```[ \t]*$", readme, re.MULTILINE | re.DOTALL)
    assert blocks, "README に sh コードブロックがありません"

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

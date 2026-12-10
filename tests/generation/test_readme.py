"""Keep the README execution example runnable with the core installation."""

import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def test_readme_example_confirms_purchase():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    example = re.search(r"^## 実行例\n.*?^```sh\n(.+?)^```$", readme, re.MULTILINE | re.DOTALL)
    assert example is not None, "README の実行例に sh コードブロックがありません"
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join((str(Path(sys.executable).parent), env["PATH"]))
    result = subprocess.run(
        ["sh", "-eu", "-c", example.group(1)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    assert result.stdout.splitlines()[-1:] == ["confirmed"], result.stdout

"""Cross-platform PyInstaller build script for HitMe Quiz."""

import os
import platform
import subprocess
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parent
    packs_dir = root / "data" / "packs"
    entry = root / "main.py"

    if not packs_dir.exists():
        print("Error: data/packs directory not found.", file=sys.stderr)
        return 1

    sep = ";" if platform.system() == "Windows" else ":"
    add_data_arg = f"{packs_dir}{sep}data/packs"

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        "HitMe-Quiz",
        "--add-data",
        add_data_arg,
        str(entry),
    ]

    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=str(root), check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())

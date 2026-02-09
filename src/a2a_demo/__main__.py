"""Entrypoint for the packaged demo. When run, starts the uvicorn server."""

from __future__ import annotations

import sys
from typing import List
import subprocess


def main(argv: List[str] | None = None) -> int:
    """Launch uvicorn as a subprocess so CLI args are passed through.

    This avoids calling `uvicorn.run` with positional CLI-like args which
    previously caused a TypeError. The subprocess approach mirrors how
    `uv run` would execute the package entry.
    """
    argv = argv or sys.argv[1:]
    default = ["a2a_demo.server:app", "--reload"]
    cmd = [sys.executable, "-m", "uvicorn"] + default + list(argv)
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())

"""Run every lesson. Prints the walkthroughs and refreshes the pictures."""

from __future__ import annotations

import runpy
from pathlib import Path


def main() -> None:
    folder = Path(__file__).resolve().parent
    for name in (
        "01_moving_averages.py",
        "02_vixfix.py",
        "03_weinstein.py",
        "04_weis_wyckoff.py",
    ):
        print()
        print("=" * 72)
        print(name)
        print("=" * 72)
        runpy.run_path(str(folder / name), run_name="__main__")


if __name__ == "__main__":
    main()

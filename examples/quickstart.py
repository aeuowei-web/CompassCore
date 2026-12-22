"""CoreCompass Quickstart — Zero-Float, Pure-Integer Multi-Hop Evidence Navigation."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from corecompass import CoreCompass


def main() -> None:
    cc = CoreCompass()
    cc.add_shell("s1", "The Helios Observatory was designed by architect Henrik Lindqvist.", title="Helios Observatory")
    cc.add_shell("s2", "Henrik Lindqvist spent his childhood in Marstrand.", title="Henrik Lindqvist")
    cc.add_shell("s3", "Marstrand is famous for the historic Carlsten Fortress.", title="Marstrand")
    cc.add_shell("s4", "Unrelated weather forecast for tomorrow.", title="Weather")

    q = "What fortress is in the childhood town of the Helios Observatory architect?"
    chain = cc.navigate(q, max_k=None)
    print("Query:", q)
    print("Autonomous Bridge Chain:", chain)


if __name__ == "__main__":
    main()

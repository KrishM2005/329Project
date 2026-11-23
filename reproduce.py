"""Regenerate all simulated output through the documented command-line programs."""
from pathlib import Path
import subprocess
import sys


def capture(filename, *args):
    with Path("results", filename).open("w", encoding="utf-8") as out:
        subprocess.run([sys.executable, *args], stdout=out, check=True)


if __name__ == "__main__":
    capture("demo.txt", "demo.py")
    capture("multi_day.json", "planner.py", "examples/checkins.json", "--days", "4")
    subprocess.run([sys.executable, "sensitivity.py"], check=True)

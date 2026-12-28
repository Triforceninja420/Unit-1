"""T-800 running showcase: walk, power walk, jog, sprint, and slowdown."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run_all import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main([] + sys.argv[1:]))

"""T-800 jump showcase: maximum standing high jump and sprint long jump."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run_all import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["--jumps"] + sys.argv[1:]))

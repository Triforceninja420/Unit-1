"""T-800 kung fu showcase: ten martial-arts moves."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run_kungfu import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main([] + sys.argv[1:]))

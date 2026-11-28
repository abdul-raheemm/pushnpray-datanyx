"""Check every CSV in data/ before you commit.

Run from the repo root:  python scripts/check_data.py
Exit code 0 = all good. Otherwise it prints plain-English problems to fix.
The rules live in cropwise/checks.py (shared with the engine).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cropwise.checks import DATA, SCHEMAS, check_file, is_numeric, main, problems  # noqa: E402,F401

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else DATA))

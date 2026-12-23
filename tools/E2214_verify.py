"""Verify newly emitted full-row panels and physical arithmetic."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2214
from tools.E2213_verify import verify

if __name__ == "__main__":
    verify(sys.argv[1], "--physical" in sys.argv, full_rows=True)

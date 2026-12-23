from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];p=(R/sys.argv[1]).resolve();assert p.is_relative_to(R/'results/E960/v1/qualification');sys.stdout.buffer.write(p.read_bytes())

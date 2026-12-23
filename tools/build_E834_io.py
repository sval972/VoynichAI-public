from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E825_io.py').read_text().replace('E825','E834')
(R/'tools/E834_io.py').open('xb').write(s.encode())

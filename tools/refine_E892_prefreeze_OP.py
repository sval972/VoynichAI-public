from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E892_io as io
p=io.local('tools/E892_verify.py');s=p.read_text(encoding='utf8');assert s.count('FIXED_FONT_LAYOUT_AND_SYNTHETIC_PREPROCESS_AGREE')==1;s=s.replace('FIXED_FONT_LAYOUT_AND_SYNTHETIC_PREPROCESS_AGREE','FIXED_ENUM_FONT_LAYOUT_AND_SYNTHETIC_PREPROCESS_AGREE');ast.parse(s);p.write_bytes(s.encode('utf8'));print('E892 pre-freeze P1 label aligned with registration; original E890 untouched')

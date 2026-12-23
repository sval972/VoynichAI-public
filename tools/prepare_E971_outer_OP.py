from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/qualify_E966_outer.py').read_bytes().decode().replace('E966','E971').replace("('empty',False)","('edge',True)");ast.parse(s);(R/'tools/qualify_E971_outer.py').open('xb').write(s.encode());write('data/metadata/E971_outer_preparation.json',dict(utc=now(),template_SHA256=sha('tools/qualify_E966_outer.py'),four_complete_entries_and_five_real_failures=True,no_source_or_actual_evaluation=True));print('E971 exact outer controls prepared, no actual evaluation.')

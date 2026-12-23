from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/qualify_E998_outer.py').read_text().replace('E998','E999');ast.parse(s);(R/'tools/qualify_E999_outer.py').open('xb').write(s.encode());write('data/metadata/E999_outer_preparation.json',dict(utc=now(),source_SHA256=sha('tools/qualify_E998_outer.py'),new_SHA256=sha('tools/qualify_E999_outer.py'),no_actual_managed_call=True));print('E999 exact outer owned fixtures prepared; no external call.')

from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E811_io as io
from tools.E811_model import derive,erase_position
io.verify();reg=io.read('data/metadata/E811_preregistration.json');rows=[derive(c) for c in reg['cases']]
io.write(io.BASE+'/derivations.json',dict(utc=io.now(),cases=rows,position_erased=[erase_position(r['graph']) for r in rows],source='E810_transcription_decision_known_development',new_source_views=0,not_canonical_strokes=True,full_encoder='NOT_READY'))
print(json.dumps(dict(cases=len(rows),source_views=0,graphs_distinct=rows[0]['graph']!=rows[1]['graph'])))

from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E540_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E540/v1');o.mkdir(parents=True,exist_ok=False);source=load('results/E498/v1/case_0.json')['input'];spans=load('results/E520/v1/legacy_scoring_segments.json');keys=load('results/E537/v1/ORACLE_PLUS_100_HASH_00_decoded_raw_keys.json');rows=[];worker=[]
for key in keys:
    identity=hashlib.sha256(json.dumps(key,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest();mapping=dict(key);words=[''.join(mapping[u] for u in q) for q in source['encoded']];segments=[dict(line_index=s['line_index'],source_word_indices=s['source_word_indices'],text=' '.join(words[i] for i in s['source_word_indices'])) for s in spans]
    rows.append(dict(identity=identity,key=key,words=words,segments=segments,key_CP_cost=sum(map(len,mapping.values())),scored_events=sum(len(s['text'])+1 for s in segments)))
    worker.append(dict(identity=identity,segments=[dict(line_index=s['line_index'],text=s['text']) for s in segments]))
assert len(rows)==16 and len({r['identity'] for r in rows})==16;rows.sort(key=lambda r:r['identity']);worker.sort(key=lambda r:r['identity']);dump(o/'audit_key_reading_bridge.json',rows);dump(o/'frozen_scoring_inputs.json',worker)
t=Path('data/metadata/E540_scoring_input_binding_v1.json');assert not t.exists();dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_scoring=True,bindings={s.as_posix():sha(s) for s in o.rglob('*') if s.is_file()}))

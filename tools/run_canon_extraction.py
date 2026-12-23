from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,time,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from src.corpus.traceable_canon import extract_canon
out=Path('results/E112/v1');assert not (out/'summary.json').exists();reg=load('data/metadata/E112_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=time.perf_counter();p='data/raw/E111_sources/canon_current.xml';raw=Path(p).read_bytes();nodes,events=extract_canon(raw);savegz(out/'nodes.jsonl.gz',nodes);savegz(out/'body_text_events.jsonl.gz',events)
annotations=[r for r in nodes if r['tag'] in ['add','choice','sic','corr']];dump(out/'annotations.json',annotations)
s=dict(status='complete',source=p,source_sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),nodes=len(nodes),tags=dict(Counter(r['tag'] for r in nodes)),body_text_events=len(events),body_characters=sum(len(r['text']) for r in events),body_text_sha256=hashlib.sha256(''.join(r['text'] for r in events).encode()).hexdigest(),paragraphs_with_annotations=sum(r['tag']=='p' and bool(r['annotation_ids']) for r in nodes),events_with_annotations=sum(bool(r['annotation_ids']) for r in events),annotation_nodes=len(annotations),books=sorted({r['book_path'] for r in nodes if r['book_path']}),inclusive_text_is_model_reading=False,normalized_corpus_created=False,main_holdout_used=False,seconds=time.perf_counter()-start)
assert sum(p.stat().st_size for p in out.iterdir())<150*1024**2 and s['seconds']<60;dump(out/'summary.json',s);print(s)

from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import seal
m=load('literature/raw/LR017_tool_manifest.json');r=load('data/metadata/LR017_preregistration.json');assert sha(r['scope'])==r['scope_sha256'] and r['before_queries'];assert (m['queries'],m['opens'],m['finds'])==(r['max_queries'],r['max_opens'],r['max_finds'])==(4,6,2) and len(m['calls'])==4
out=[];texts=[]
for c in m['calls']:
    s=''.join(load(p)['text'] for p in c['chunks']);assert len(s.encode('utf-16-le'))//2==c['characters']
    if c['return_type']!='string':json.loads(s)
    p=Path('literature/raw')/(c['key']+'.txt');assert not p.exists();p.write_text(s,encoding='utf-8',newline='');assert p.read_bytes()==s.encode('utf-8');texts.append(s);out.append(dict(key=c['key'],path=p.as_posix(),sha256=sha(p),chunks={p:sha(p) for p in c['chunks']},args=c['args'],utf16_characters=c['characters'],utf8_bytes=len(p.read_bytes())))
t='\n'.join(texts);anchors=['754633','1082','403','five','curved','vertical','keynote2.pdf'];assert all(a.lower() in t.lower() for a in anchors)
O=Path('results/LR017');assert not O.exists();O.mkdir();dump(O/'retention_manifest.json',dict(status='pass',sources=out,queries=4,retrieval_attempts=6,finds=2,exact_tool_returns=True,scope_closed=True,original_paper_fulltext_access=False,keynote_fulltext_access=False))
p='reports/LR017_PALEOGRAPHIC_EVIDENCE_ACCESS_REVIEW.md';assert 'Plain-language explanation' in Path(p).read_text(encoding='utf-8');dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),report_sha256=sha(p),roundtrips=4,chunks=sum(len(x['chunks']) for x in out),anchors=anchors,public_examples_documentary_only=True,no_independent_hand_assignment_or_unit_or_meaning_claim=True))
paths=[r['scope']]+[p.as_posix() for p in Path('literature/raw').glob('LR017*') if p.is_file()]+[p.as_posix() for p in Path('literature/raw/LR017_tool_chunks').glob('*') if p.is_file()]
n=seal('LR017',p,'LR017 primary paleographic review bounded:original2020paper/keynote fulltext unavailable; authoraccount read, physical-mark/unit/meaning distinctions retained.4queries/6retrievals/2finds/4exactreturns verified; no independent hand attribution or translation.',paths,'primary documentary handwriting evidence and explicit fulltext access limits; public examples excluded from feature and anchor inputs');print(dict(status='sealed',paths=n))

from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import seal
m=load('literature/raw/LR016_tool_manifest.json');r=load('data/metadata/LR016_preregistration.json')
assert sha(r['scope'])==r['scope_sha256'] and r['before_queries']
assert (m['queries'],m['opens'],m['finds'])==(r['max_queries'],r['max_opens'],r['max_finds'])==(4,8,4)
assert len(m['calls'])==5
out=[];alltext=[]
for c in m['calls']:
    s=''.join(load(p)['text'] for p in c['chunks']);assert len(s.encode('utf-16-le'))//2==c['characters']
    if c['return_type']!='string':json.loads(s)
    p=Path('literature/raw')/(c['key']+'.txt');assert not p.exists();p.write_text(s,encoding='utf-8',newline='')
    assert p.read_bytes()==s.encode('utf-8')
    out.append(dict(key=c['key'],path=p.as_posix(),sha256=sha(p),chunks={p:sha(p) for p in c['chunks']},args=c['args'],return_type=c['return_type'],utf16_characters=c['characters'],utf8_bytes=len(p.read_bytes())))
    alltext.append(s)
text='\n'.join(alltext)
anchors=['Mann-Whitney','self-citation','generalization','75','3,500','canFollow','Scribe 1','Generating Stop-Word']
assert all(a.lower() in text.lower() for a in anchors)
O=Path('results/LR016');O.mkdir();dump(O/'retention_manifest.json',dict(status='pass',sources=out,queries=4,opens=8,finds=4,exact_tool_returns=True,scope_closed=True))
p='reports/LR016_LATENT_SEMANTIC_ANALYSIS_REVIEW.md';assert 'Plain-language explanation' in Path(p).read_text(encoding='utf-8')
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),report_sha256=sha(p),roundtrips=5,chunks=sum(len(x['chunks']) for x in out),anchors=anchors,published_native_examples_documentary_discovery_only=True,no_replication_or_native_semantic_claim=True))
paths=[r['scope']]+[p.as_posix() for p in Path('literature/raw').glob('LR016*') if p.is_file()]+[p.as_posix() for p in Path('literature/raw/LR016_tool_chunks').glob('*') if p.is_file()]
n=seal('LR016',p,'LR016 bounded primary LSA review complete:4queries/8opens/4finds/5exactreturns retained. Similarity locates structure but does not identify meaning; source-free abrupt-boundary/control test proposed, no native replication or translation.',paths,'bounded primary documentary LSA review; method-specific control proposed and native exposure excluded');print(dict(status='sealed',paths=n))

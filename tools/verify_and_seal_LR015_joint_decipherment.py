from pathlib import Path
import json, sys
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha
from tools.research_checkpoint_helpers import seal
m = load('literature/notes/LR015_retention_manifest.json')
reg = load('data/metadata/LR015_preregistration.json')
assert sha(reg['scope']) == reg['scope_sha256'] and reg['before_queries']
assert m['queries_used'] == reg['max_queries'] == 4 and m['opens_used'] == reg['max_opens'] == 5
texts = {}
for r in m['sources']:
    raw = Path(r['path']).read_bytes(); assert sha(r['path']) == r['sha256'] and len(raw) == r['utf8_bytes']
    recovered = ''.join(json.loads(Path(p).read_bytes().decode('utf-8')) for p,h in r['chunks'].items() if sha(p) == h)
    assert recovered.encode('utf-8') == raw and len(recovered.encode('utf-16-le'))//2 == r['utf16_length']
    texts[r['key']] = recovered
alltext = ''.join(c for c in '\n'.join(texts.values()) if ord(c)>=32 or c in '\n\t')
anchors = ['D08-1085', 'D11-1029', 'P13-1154', 'integer', 'Hungarian', 'non-convex', 'HISTOGRAM', 'optimistic', 'n:m', 'future research']
assert all(a.lower() in alltext.lower() for a in anchors)
p = Path('literature/notes/LR015_JOINT_DECIPHERMENT_REVIEW.md')
assert 'Plain-language explanation' in p.read_text(encoding='utf-8')
O = Path('results/LR015'); O.mkdir(exist_ok=True)
dump(O/'validation.json', dict(status='pass', raw_roundtrips=5, utf16_characters=sum(r['utf16_length'] for r in m['sources']), chunks=sum(len(r['chunks']) for r in m['sources']), primary_method_anchors=anchors, verifier_sha256=sha(__file__), report_sha256=sha(p), no_local_replication_or_native_claim=True))
paths = [x.as_posix() for x in Path('literature/raw').glob('LR015*') if x.is_file()]
paths += [x.as_posix() for x in Path('literature/raw/LR015_tool_chunks').glob('*') if x.is_file()]
paths += [x.as_posix() for x in Path('literature/notes').glob('LR015*') if x.is_file()]
note = 'LR015 bounded primary decipherment review complete:4 queries/5 opens/5 exact tool strings/45 chunks retained. Exact optimization, block alternation and partial-key beams are established prior art; model/search/family errors remain separate. No local replication or historical-key claim; E233 unchanged.'
n = seal('LR015', p.as_posix(), note, paths, 'bounded primary documentary review with explicit partial-reading limits; no experiments or native inference')
print(dict(status='sealed', paths=n))

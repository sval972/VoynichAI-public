from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];base=R/'results/E797/v1/metadata_reading'
plan=json.loads((base/'plan.json').read_text());assert plan['ready'] and plan['after_terminal_audit']
assert hashlib.sha256((R/plan['source_index_path']).read_bytes()).hexdigest()==plan['source_index_sha256']
for c in plan['chunks']:
    receipt=base/f"view_{c['index']:03d}.json"
    if not receipt.exists():
        p=R/c['path'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==c['sha256'] and len(raw.decode())==c['characters']
        with receipt.open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),chunk=c,emitted_to_guard_log_for_same_agent_reading=True,independent_human=False,image_views=0),f,indent=2);f.write('\n')
        print(raw.decode());break
else:raise RuntimeError('All index chunks already emitted; no repeat')

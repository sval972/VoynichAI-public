from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def main(index):
    assert type(index) is int and index in (0,1)
    for name in ['preregistration','code_freeze']:
        for p,h in json.loads((R/f'data/metadata/LR142_{name}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
    d=R/'literature/notes/LR142'
    if index==0:d.mkdir(exist_ok=False)
    else:
        decision=json.loads((d/'01_document_decision.json').read_text());assert decision['allow_next_document'] and not decision['shared_block']
        assert (d/'01_document_return.json').exists()
    reg=json.loads((R/'data/metadata/LR142_preregistration.json').read_text())
    with (d/f'{index+1:02d}_document_intent.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='document',index=index,args=reg['expected_arguments'][index]),f,indent=2);f.write('\n')
    print(f'LR142 document{index} exact intent persisted; no source call')

"""Additive bounded runtime metadata observation; no source/folio reopening."""
from pathlib import Path
import sys,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_io import read,write,sha,now,BASE
a=read(BASE+'/independent_audit.json')
assert a['P0']=='NOT_READY_TECHNICAL_GATE' and a['P1']=='NOT_READY'
assert not (R/'data/metadata/E901_exposure_log.json').exists()
rows=[]
for role in ['producer','reference']:
    p=BASE+'/run/'+role+'.json';r=read(p);ds=r['denied_events']
    assert len(ds)<=4
    items=[]
    for item in ds:
        raw=item.get('path');path=Path(raw) if raw else None
        expected=R/'tools/__pycache__'/('E901_'+role+'.cpython-313.pyc')
        known=path is not None and path.resolve()==expected.resolve()
        items.append(dict(event=item.get('event'),writing=item.get('writing'),
            kind='OWN_IMPLEMENTATION_OPTIONAL_BYTECODE_PATH' if known else 'UNCLASSIFIED_PATH_NOT_DISPLAYED',
            path_SHA256=hashlib.sha256(raw.encode('utf8')).hexdigest() if raw else None,
            exists_at_observation=path.exists() if known else None))
    rows.append(dict(role=role,receipt_path=p,receipt_SHA256=sha(p),denial_count=len(ds),items=items,
        own_metadata_checks_all_true=all(r['checks'].values()),
        denial_caller_not_traced=True,denied_file_contents_not_read_by_this_observation=True))
write('data/metadata/E901_denial_observation_OP.json',dict(utc=now(),
    original_final_SHA256=sha(BASE+'/independent_audit.json'),roles=rows,
    original_final_and_gate_unchanged=True,no_historical_cause_backfill=True,
    observation_is_runtime_metadata_only=True))
summary=json.dumps(rows,ensure_ascii=True,indent=2)
assert len(summary)<=3000
print(summary)

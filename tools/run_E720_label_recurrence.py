from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.label_recurrence import count_recurrence
from tests.test_label_recurrence import LabelRecurrenceTests
start=time.perf_counter();reg=load('data/metadata/E720_preregistration.json')
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E720_'+n+'.json')['bindings'])
out=Path('results/E720/v1');assert not out.exists();out.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(LabelRecurrenceTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
with gzip.open('results/E719/v1/TRAIN_source_rows.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
ready=load('results/E719/v1/readiness.json');pairs=load('results/E719/v1/pairs.json');candidates=load('results/E719/v1/candidates.json');split=load('data/metadata/folio_split.json')
assert len(candidates)==17
labels=[]
for c in candidates:
    z=rows[c['source_indices']['ZL']];i=rows[c['source_indices']['IT']];assert z['strict_tokens']==i['strict_tokens'] and len(z['strict_tokens'])==1
    labels.append(dict(locus_id=c['locus_id'],word=z['strict_tokens'][0],page=c['page'],folio_group=c['folio_group'],split='train',role=c['role'],source_indices=c['source_indices']))
targets={'PAIRED_EQUAL':[],'ZL_PLAIN':[],'IT_PLAIN':[]}
for p in pairs:
    if p['paired_plain_equal'] and p['role'] in ('P0','P1'):
        z=rows[p['source_indices']['ZL']];i=rows[p['source_indices']['IT']];assert z['strict_tokens']==i['strict_tokens']
        targets['PAIRED_EQUAL'].append(dict(locus_id=p['locus_id'],tokens=z['strict_tokens'],page=p['page'],folio_group=p['folio_group'],split='train',role=p['role'],source_indices=p['source_indices']))
for ix,(r,q) in enumerate(zip(rows,ready)):
    assert r['split']=='train' and split[r['folio_group']]['split']=='train'
    if q['plain'] and r['locus_type'] in ('P0','P1'):
        targets[r['source_id']+'_PLAIN'].append(dict(locus_id=r['locus_id'],tokens=r['strict_tokens'],page=r['page'],folio_group=r['folio_group'],split='train',role=r['locus_type'],source_indices={r['source_id']:ix}))
dump(out/'labels.json',labels);dump(out/'targets.json',targets);result=count_recurrence(labels,targets)
dump(out/'records.json',result['records']);savegz(out/'hits.jsonl.gz',result['hits']);dump(out/'summary.json',result['summary'])
assert time.perf_counter()-start<reg['phase_seconds'] and sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_byte_cap']
dump(out/'run_receipt.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=tested.testsRun,label_rows=len(labels),records=len(result['records']),hit_records=len(result['hits']),seconds=time.perf_counter()-start,no_protected_or_new_raw_source=True))
print(result['summary'])

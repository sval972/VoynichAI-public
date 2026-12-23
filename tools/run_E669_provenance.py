from pathlib import Path
import sys,json,gzip,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.ivtff_origin_ledger import origin_ledger
from src.corpus.local_evidence import describe_local
from tools.E669_inventory_tables import Inventory
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E669_'+n+'.json')['bindings'])
p=load('data/metadata/E669_preregistration.json');out=Path('results/E669/v1/PROVENANCE');out.mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_local_evidence.py');assert suite.countTestCases()==12
tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();dump(out/'fixtures.json',dict(passed=True,tests=tr.testsRun))
split=load('data/metadata/folio_split.json');old={(r['view'].split('|')[0],r['locus_id']):r['eligible'] for r in read('results/E030/v1/eligibility.jsonl.gz') if r['view'].endswith('|strict-v1')}
table=Inventory();seen=set();groups=set();pages=set();segments=0;complete=True;start=time.monotonic()
with (out/'all_train_origins.jsonl.gz').open('xb') as rawout,gzip.GzipFile(fileobj=rawout,mode='wb',mtime=0) as stream,Path('data/processed/loci.jsonl').open(encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['split']!='train' or r['source_id'] not in ['ZL','IT']:continue
        assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
        if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:complete=False;break
        k=(r['source_id'],r['locus_id']);assert k not in seen and k in old;seen.add(k)
        d=origin_ledger(r['raw_text']);assert d['cleaned_text']==r['text_without_comments'] and [s['text'] for s in d['segments']]==r['segments'] and [b['legacy_boundary_type'] for b in d['boundaries']]==r['boundaries']
        desc=describe_local(r,d,old[k]);entry=dict(source_record=r,origin_ledger=d,descriptors=desc)
        stream.write((json.dumps(entry,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'));table.add(r,d,desc);segments+=len(d['segments']);groups.add(r['folio_group']);pages.add(r['page'])
        assert rawout.tell()<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE' if complete else 'CENSORED',records=len(seen),segments=segments,seconds=time.monotonic()-start,tables=table.value()))
dump(out/'training_exposure.json',dict(all_selected_rows_train=True,folio_groups=sorted(groups),pages=sorted(pages),record_keys=[list(k) for k in sorted(seen)],no_new_images_or_protected_features=True,old_source_and_eligibility_unchanged=True))
print(dict(records=len(seen),segments=segments,seconds=time.monotonic()-start))

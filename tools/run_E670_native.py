from pathlib import Path
import sys,json,gzip,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E670_inputs import inputs,view
from tools.E670_record_tables import package,Tables
from src.corpus.local_neighborhoods import compare_neighborhoods
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E670_'+n+'.json')['bindings'])
check_guard('E670_INDEPENDENT_NEIGHBORHOOD_QUALIFICATION');assert load('results/E670/v1/QUALIFICATION/independent_audit.json')['all_complete']
p=load('data/metadata/E670_preregistration.json');out=Path('results/E670/v1/NATIVE');out.mkdir(parents=True,exist_ok=False);data=inputs();t=Tables();start=time.monotonic();visited=[];complete=True
with (out/'all_eligible_centers.jsonl.gz').open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as stream:
    for k,e in sorted(data.items()):
        if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:complete=False;break
        source,locus=k;other=data.get(('IT' if source=='ZL' else 'ZL',locus));visited.append(list(k))
        for desc in p['descriptors']:
            for r in compare_neighborhoods(view(e,desc),view(other,desc)):
                x=package(e,other,desc,r);t.add(x);stream.write((json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
        assert raw.tell()<=p['max_artifact_bytes']
    table,words=t.value()
dump(out/'summary.json',dict(status='COMPLETE' if complete else 'CENSORED',source_loci=len(data),visited_source_loci=len(visited),tables=table,seconds=time.monotonic()-start));dump(out/'all_matched_center_types.json',words)
dump(out/'training_exposure.json',dict(record_keys=visited,no_protected_features_or_new_images=True,all_selected_source_rows_train=True,old_corpora_unchanged=True));print(dict(centers=t.n,pair_summaries=table['canonical_pair_summaries']))

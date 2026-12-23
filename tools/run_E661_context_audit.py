from pathlib import Path
import sys,collections,json,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.repeated_word_contexts import target_occurrences,context_slot
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E661_'+n+'.json')['bindings'])
p=load('data/metadata/E661_preregistration.json');out=Path('results/E661/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_repeated_word_contexts.py'));assert tr.wasSuccessful()
powers=[r for r in read('results/E660/v1/INPUT/native_type_powers.jsonl.gz') if r['representation']=='EVA_CODEPOINT' and r['power']['maximal_exponent']>1]
types={v:{r['word'] for r in powers if r['view']==v} for v in ['ZL|strict-v1','IT|strict-v1']}
records=read('results/E030/v1/records.jsonl.gz');split=load('data/metadata/folio_split.json')
targets=target_occurrences(records,types,split);assert len(targets)==21 and len(set.union(*types.values()))==9
lids={r['locus_id'] for r,i in targets};index={(r['view'],r['locus_id']):r for r in records if r['locus_id'] in lids}
eligibility={(r['view'],r['locus_id']):r for r in read('results/E030/v1/eligibility.jsonl.gz') if r['locus_id'] in lids}
raw={}
with Path('data/processed/loci.jsonl').open(encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['split']!='train' or r['source_id'] not in ['ZL','IT'] or r['locus_id'] not in lids:continue
        assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];k=(r['source_id'],r['locus_id']);assert k not in raw;raw[k]=r
rows=[];statuses=collections.Counter();cross=collections.Counter()
for target,i in targets:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:raise RuntimeError('CENSORED target audit; no complete claim')
    contexts=[]
    for view in p['views']:
        source=view.split('|')[0];context=context_slot(target,i,view,index.get((view,target['locus_id'])),eligibility.get((view,target['locus_id'])),raw.get((source,target['locus_id'])))
        for r in [context['processed_source_row'],context['record']]:
            if r is not None:assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
        contexts.append(context);statuses[context['status']]+=1
    other=('IT' if target['view'].startswith('ZL') else 'ZL')+'|strict-v1'
    otherstatus=next(c['status'] for c in contexts if c['view']==other);cross[otherstatus]+=1
    rows.append(dict(target=target,token_index=i,word=target['tokens'][i],within_locus_position='first' if i==0 else 'last' if i+1==len(target['tokens']) else 'interior',contexts=contexts,other_strict_view=other,other_strict_status=otherstatus))
savegz(out/'all_repeated_contexts.jsonl.gz',rows)
dump(out/'summary.json',dict(status='COMPLETE',fixtures=tr.testsRun,strict_target_occurrences=len(rows),policy_slots=sum(len(r['contexts']) for r in rows),union_types=sorted(set.union(*types.values())),all_slot_status_counts=dict(statuses),other_strict_status_counts=dict(cross),source_loci_by_witness=dict(collections.Counter(k[0] for k in raw)),seconds=time.monotonic()-start,no_boundary_repair_or_model_rerun=True))
dump(out/'training_exposure.json',dict(all_selected_source_rows_train=True,selected_locus_ids=sorted(lids),source_records_retained=len(raw),no_new_images_or_protected_text=True,original_raw_sources_or_word_boundaries_unchanged=True))
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
print(dict(targets=len(rows),slots=126,other_strict_counts=dict(cross)))


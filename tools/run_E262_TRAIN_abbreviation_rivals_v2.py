from pathlib import Path
from collections import Counter
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.abbreviation_rival_inventory import occurrences,counterparts,summarize
o=Path('results/E262/v2');reg=load('data/metadata/E262_preregistration_v2.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'reference_records.jsonl.gz').exists()
lines=readgz('results/E253/v1/line_concordance.jsonl.gz');split=load('data/metadata/folio_split.json');excluded=set(reg['documentary_excluded_groups']);records=[];summaries={}
for view,side in (('ZL_strict-v1','left_references'),('IT_strict-v1','right_references')):
    selected=[];counts=Counter();groups=Counter();refs=[]
    for j,line in enumerate(lines):
        assert split[line['folio_group']]['split']=='train'
        for k,ref in enumerate(line[side]):
            row=ref['input_row'];assert row['folio_group']==line['folio_group'] and row['page']==line['page'] and row['locus_id']==line['locus_id']
            word=row['token'];reason='DOCUMENTARY_GROUP' if line['folio_group'] in excluded else 'NON_LOWERCASE_TOKEN' if not word or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in word) else None
            item=dict(view=view,E253_line_index=j,reference_index=k,original_reference=ref,excluded_reason=reason,occurrences=[])
            if reason is None:item['occurrences']=occurrences(word,row['token_index']);selected.append(item);counts[word]+=1;groups[line['folio_group']]+=1
            refs.append(item)
            if time.perf_counter()-begin>600:savegz(o/'incomplete_reference_records.jsonl.gz',records+refs);dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
    tokenrows=[r for item in selected for r in item['occurrences']];typerows=[r for w in sorted(counts) for r in occurrences(w,0)];cps=[]
    for item in selected:
        item['counterparts']=counterparts(item['original_reference']['input_row']['token'],item['occurrences'],counts);cps.extend(item['counterparts'])
    summaries[view]=summarize(tokenrows,typerows,cps)
    summaries[view]['coverage']=dict(original_references=len(refs),selected_references=len(selected),unique_selected_words=len(counts),groups=dict(sorted(groups.items())),excluded_reasons=dict(Counter(r['excluded_reason'] for r in refs if r['excluded_reason'])),benched_occurrences=sum(r['benched'] for r in tokenrows))
    records.extend(refs)
    print(dict(view=view,selected_references=len(selected),ordinary_occurrences=sum(not r['benched'] for r in tokenrows)),flush=True)
savegz(o/'reference_records.jsonl.gz',records);dump(o/'witness_summaries.json',summaries)
pred={name:all(s['predictions'][name] for s in summaries.values()) for name in next(iter(summaries.values()))['predictions']}
dump(o/'summary.json',dict(predictions=pred,joint_descriptive_pass=all(pred.values()),views=2,original_reference_rows=len(records),TRAIN_only=True,witnesses_not_independent=True,no_representation_or_sound_or_translation_adoption=True))
dump(o/'execution.json',dict(seconds=time.perf_counter()-begin,original_reference_rows=len(records),source_unchanged=True));print(load(o/'summary.json'))

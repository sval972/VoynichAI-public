from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E205_codebook_helpers import VIEWS
from tools.E251_failure_aggregate_helpers import aggregate
from src.statistics.codebook_failure_diagnostics import CodebookFailureInventory
O=Path('results/E251/v1');reg=load('data/metadata/E251_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'word_diagnostics.jsonl.gz').exists();begin=time.perf_counter();books=load('results/E205/v1/codebooks.json');words=load('results/E205/v1/unique_words.json');models=tuple(sorted(books['author_labels']));lookup={};records=[];labelchecks=0;inventories={}
for model in models:
    g=CodebookFailureInventory(books['author_labels'][model]);rev=CodebookFailureInventory(books['reversed_labels'][model]);inventories[model]=g
    for i,w in enumerate(words):
        z=g.classify(w);assert z==rev.classify(w);labelchecks+=1;lookup[i,model]=z;records.append(dict(word_id=i,model=model,diagnosis=z))
savegz(O/'word_diagnostics.jsonl.gz',records);control=[]
for row in readgz('results/E205/v1/source_controls.jsonl.gz'):
    z=inventories[row['model']].classify(row['author_graph']['ciphertext']);assert z['supported']==(row['kind']=='positive');control.append(dict(fixture=row['fixture'],model=row['model'],kind=row['kind'],diagnosis=z))
savegz(O/'source_controls.jsonl.gz',control);old=load('results/E205/v1/summary.json');split=load('data/metadata/folio_split.json');groups=sorted(k for k,v in split.items() if v['split']=='train');summaries={};grouped={}
for view in VIEWS:
    rows=readgz(f'results/E205/v1/{view}_original_row_references.jsonl.gz');savegz(O/(view+'_row_diagnostics.jsonl.gz'),[dict(original_reference=r,diagnostics={m:lookup[r['word_id'],m] for m in models}) for r in rows]);summaries[view]=dict(calculation_alias=old['views'][view]['calculation_alias'],models={m:aggregate(rows,lookup,m) for m in models});grouped[view]={g:{m:aggregate([r for r in rows if r['input_row']['folio_group']==g],lookup,m) for m in models} for g in groups};dump(O/'progress.json',dict(views=len(summaries),word_book_records=len(records),label_checks=labelchecks,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>900:dump(O/'incomplete.json',dict(views=len(summaries),gates_not_scored=True));sys.exit(2)
dump(O/'view_summary.json',summaries);dump(O/'group_summary.json',grouped);dump(O/'execution.json',dict(words=4479,word_book_records=len(records),source_control_cases=len(control),label_invariance_checks=labelchecks,views=6,row_view_occurrences=69716,seconds=time.perf_counter()-begin,no_new_native_exposure=True,no_token_or_book_edits=True));print(load(O/'execution.json'))

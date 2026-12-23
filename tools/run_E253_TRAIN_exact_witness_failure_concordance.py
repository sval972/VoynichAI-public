from pathlib import Path
from collections import Counter
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.exact_line_concordance import concordance
from tools.E205_codebook_helpers import validate_rows
O=Path('results/E253/v1');reg=load('data/metadata/E253_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'line_concordance.jsonl.gz').exists();split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];groups=sorted(g for g,v in split.items() if v['split']=='train');assert len(groups)==47
views=('ZL_strict-v1','IT_strict-v1');sources=[readgz(f'results/E205/v1/{v}_original_row_references.jsonl.gz') for v in views]
for rows in sources:validate_rows([r['input_row'] for r in rows],split,folds)
assert tuple(map(len,sources))==(5682,14251);lines=concordance(*sources);savegz(O/'line_concordance.jsonl.gz',lines);lookup={(r['word_id'],r['model']):r['diagnosis'] for r in readgz('results/E251/v1/word_diagnostics.jsonl.gz')};words=load('results/E205/v1/unique_words.json');paired=[]
for i,line in enumerate(lines):
    if line['status']=='identical':
        for a,b in zip(line['left_references'],line['right_references']):
            assert a['word_id']==b['word_id'] and words[a['word_id']]==a['input_row']['token']==b['input_row']['token'];paired.append(dict(line_index=i,token_index=a['input_row']['token_index'],left_reference=a,right_reference=b,diagnoses={m:lookup[a['word_id'],m] for m in ('v1','v2')}))
    if (i+1)%128==0:
        dump(O/'progress.json',dict(lines=i+1,paired_positions=len(paired),seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>1800:dump(O/'incomplete.json',dict(lines=i+1,gates_not_scored=True));sys.exit(2)
savegz(O/'identical_line_token_diagnoses.jsonl.gz',paired)
def counts(rows):return {m:dict(Counter({c:0 for c in ('SUPPORTED','OUTSIDE_CHARACTER_INVENTORY','KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END')})+Counter(r['diagnoses'][m]['category'] for r in rows)) for m in ('v1','v2')}
# Explicit zeros are retained even though Counter addition normally drops them.
def allcounts(rows):return {m:{c:sum(r['diagnoses'][m]['category']==c for r in rows) for c in ('SUPPORTED','OUTSIDE_CHARACTER_INVENTORY','KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END')} for m in ('v1','v2')}
coverage=dict(Counter(r['status'] for r in lines));categories=allcounts(paired);bygroup={g:dict(line_statuses={s:sum(r['folio_group']==g and r['status']==s for r in lines) for s in ('identical','different','left_only','right_only')},paired_positions=sum(r['left_reference']['input_row']['folio_group']==g for r in paired),categories=allcounts([r for r in paired if r['left_reference']['input_row']['folio_group']==g])) for g in groups};dump(O/'coverage.json',dict(line_statuses={s:coverage.get(s,0) for s in ('identical','different','left_only','right_only')},original_row_counts=dict(zip(views,map(len,sources))),identical_line_paired_positions=len(paired),categories=categories));dump(O/'group_summary.json',bygroup);dump(O/'execution.json',dict(seconds=time.perf_counter()-begin,lines=len(lines),paired_positions=len(paired),original_rows=19933,TRAIN_only=True));print(dict(status='generated',lines=len(lines)))

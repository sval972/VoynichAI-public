from pathlib import Path
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from src.statistics.component_cut_necessity import ComponentCutNecessity as C
O=Path('results/E258/v1');reg=load('data/metadata/E258_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'sourcefree').exists();(O/'sourcefree').mkdir();glyphs=['a','b','aa','ab','ba','bb'];count=0;barriers=0;illustrations={};totals=dict(mandatory_cuts=0,optional_cuts=0,never_cuts=0,zero_path_cuts=0,positive_minimum_no_mandatory_cases=0)
for mask in range(1,64):
    book={g:['X','Y'] if len(g)==1 else ['Z'] for j,g in enumerate(glyphs) if mask&(1<<j)};kernel=C(book);rows=[]
    for n in range(1,7):
        for letters in product('ab',repeat=n):
            text=''.join(letters)
            for cm in range(1<<(n-1)):
                cuts=[i+1 for i in range(n-1) if cm&(1<<i)];indices=[0]+cuts+[n];tokens=[text[i:j] for i,j in zip(indices,indices[1:])];r=kernel.analyze(tokens);rows.append(dict(book_mask=mask,text=text,cut_mask=cm,result=r));count+=1;barriers+=1<<len(cuts)
                for c in r['cut_roles']:totals[{'MANDATORY_CROSSING':'mandatory_cuts','OPTIONAL_CROSSING':'optional_cuts','NEVER_CROSSED':'never_cuts','NO_COMPLETE_PATH':'zero_path_cuts'}[c['role']]]+=1
                if r['minimum_crossed_cuts'] and all(c['role']!='MANDATORY_CROSSING' for c in r['cut_roles']):totals['positive_minimum_no_mandatory_cases']+=1;illustrations.setdefault('positive_minimum_no_mandatory',rows[-1])
    assert len(rows)==2730;savegz(O/'sourcefree'/f'{mask:02d}.jsonl.gz',rows);dump(O/'progress.json',dict(book_mask=mask,cases=count,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(book_mask=mask,gates_not_scored=True));sys.exit(2)
assert (count,barriers)==(171990,1175706);dump(O/'sourcefree_summary.json',dict(cases=count,barrier_subset_checks_planned=barriers,totals=totals,illustrations=illustrations))
books=load('results/E205/v1/codebooks.json')['author_labels'];old=[r for p in sorted(Path('results/E256/v1/units').glob('*.jsonl.gz')) for r in readgz(p)];oldlookup={(r['view'],r['page'],r['locus_id'],r['model']):r for r in old};native=[]
for case in load('results/E255/v1/selection.json'):
    failure=next(s for s in case['slots'] if s['kind']=='failure');line=failure['line'];assert line['status']=='identical';tokens=[r['input_row']['token'] for r in line['left_references']];assert tokens==[r['input_row']['token'] for r in line['right_references']]
    for m in ('v1','v2'):
        r=C(books[m]).analyze(tokens);prev=oldlookup['ZL_strict-v1',line['page'],line['locus_id'],m]['result'];assert (r['total_labelled_paths'],r['boundary_respecting_paths'],r['minimum_crossed_cuts'])==(prev['gap_spanning_paths'],prev['boundary_respecting_paths'],prev['minimum_recorded_gaps_spanned']);native.append(dict(page=line['page'],locus_id=line['locus_id'],model=m,E255_event_id=failure['event_id'],original_concordant_line=line,result=r))
assert len(native)==6;dump(O/'native_fixed_cases.json',native);dump(O/'execution.json',dict(sourcefree_cases=count,native_records=6,seconds=time.perf_counter()-begin,no_new_image_adjudication=True));print(dict(status='generated',cases=count,native_records=6))

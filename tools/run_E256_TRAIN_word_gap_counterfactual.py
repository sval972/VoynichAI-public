from pathlib import Path
from collections import Counter
from math import prod
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.boundary_component_inventory import BoundaryComponentInventory
O=Path('results/E256/v1');reg=load('data/metadata/E256_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();lines=readgz('results/E253/v1/line_concordance.jsonl.gz');books=load('results/E205/v1/codebooks.json')['author_labels'];g={m:BoundaryComponentInventory(b) for m,b in books.items()};lookup={(r['word_id'],r['model']):r['diagnosis']['paths'] for r in readgz('results/E251/v1/word_diagnostics.jsonl.gz')};total=refs=0
for view,side in (('ZL_strict-v1','left_references'),('IT_strict-v1','right_references')):
    selected=[(i,r) for i,r in enumerate(lines) if r[side]];assert len(selected)==(682 if view=='ZL_strict-v1' else 1575);block=[]
    for j,(i,line) in enumerate(selected):
        rows=line[side];tokens=[r['input_row']['token'] for r in rows];refs+=len(rows)
        for m in ('v1','v2'):
            out=g[m].analyze(tokens);assert out['boundary_respecting_paths']==prod(lookup[r['word_id'],m] for r in rows);block.append(dict(view=view,view_line_index=j,E253_line_index=i,folio_group=line['folio_group'],page=line['page'],locus_id=line['locus_id'],original_references=rows,model=m,result=out));total+=1
        if (j+1)%128==0 or j+1==len(selected):
            savegz(O/'units'/f'{view}_{j+1-len(block)//2:04d}.jsonl.gz',block);block=[];dump(O/'progress.json',dict(view=view,lines=j+1,line_book_records=total,original_reference_rows=refs,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
            if time.perf_counter()-begin>1800:dump(O/'incomplete.json',dict(view=view,lines=j+1,gates_not_scored=True));sys.exit(2)
assert (total,refs)==(4514,19933);dump(O/'execution.json',dict(line_book_records=total,view_lines=2257,original_reference_rows=refs,seconds=time.perf_counter()-begin,no_token_or_book_repair=True));print(dict(status='generated',records=total))

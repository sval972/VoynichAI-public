from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E668_candidates import candidates
from tools.E668_independent_origin import verify_origin
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.ivtff import text_view
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E668_'+n+'.json')['bindings'])
check_guard('E668_ORIGIN_QUALIFICATION');out=Path('results/E668/v1/QUALIFICATION');s=load(out/'summary.json');assert s['status']=='COMPLETE' and load(out/'fixtures.json')==dict(passed=True,tests=16)
counts=collections.Counter();pieces=origins=segments=0
rows=list(read(out/'cases.jsonl.gz'));assert len(rows)==4096
for row,case in zip(rows,candidates(),strict=True):
    assert row['case_id']==case['case_id'] and row['raw']==case['raw'];status=row['legacy']['status'];assert status==row['origin']['status'];counts[status]+=1
    if status=='REJECTED':
        try:text_view(case['raw'])
        except ValueError:pass
        else:raise AssertionError('Old parser accepted rejected case')
    else:
        d=row['origin']['value'];assert verify_origin(case['raw'],d)==row['legacy']['value'];pieces+=len(d['raw_pieces']);origins+=len(d['clean_character_origins']);segments+=len(d['segments'])
assert dict(counts)==s['counts']
dump(out/'independent_audit.json',dict(all_complete=True,cases=len(rows),fixtures=16,counts=dict(counts),raw_pieces_checked=pieces,clean_character_origins_checked=origins,segments_checked=segments,no_producer_import=True,P1='PASS',P2='PASS',P3='PASS',P4='PASS'));print(dict(counts=dict(counts),pieces=pieces,origins=origins,segments=segments))

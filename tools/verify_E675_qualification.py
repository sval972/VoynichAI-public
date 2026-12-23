from pathlib import Path
import sys,itertools,collections,time,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E675_candidates import finite_cases,chunk_controls
from tools.E675_independent_modular import verify,exhaustive
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E675_'+n+'.json')['bindings'])
check_guard('E675_MODULAR_QUALIFICATION');out=Path('results/E675/v1/QUALIFICATION');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['fixtures']==16 and s['records']==4352
expected=itertools.chain((('FINITE',c) for c in finite_cases()),(('CONSTANT_CHUNKS',c) for c in chunk_controls()));counts=collections.Counter();assignments=0;start=time.monotonic()
for row,(family,c) in zip(read(out/'cases.jsonl.gz'),expected,strict=True):
    assert row['family']==family and row['case']==c;r=row['result'];verify(c['A'],c['B'],c['prime'],r);counts[family]+=1
    if family=='FINITE':ok,checks=exhaustive(c['A'],c['B'],c['prime']);assignments+=checks;assert (r['status']=='MODULAR_RELAXATION_FEASIBLE')==ok
    else:
        assert r['status']=='MODULAR_RELAXATION_FEASIBLE';X=c['known_integer_count_map'];assert all(sum(a*x[col] for a,x in zip(ar,X))==br[col] for ar,br in zip(c['A'],c['B']) for col in range(len(c['alphabet'])))
        assert all(''.join(c['chunks'][u] for u in line)==text for line,text in zip(c['source_lines'],c['answers']))
        def literal_project(text):
            output=[]
            for ch in text:
                if c['answer_view']=='NONLAYOUT_LITERAL_V1':value='' if ch.isspace() else ch
                elif not unicodedata.category(ch).startswith('L'):value=''
                elif 'A'<=ch<='Z':value=chr(ord(ch)+32)
                else:value={'Ä':'ä','Ö':'ö','Ü':'ü'}.get(ch,ch)
                output.append(value)
            return ''.join(output)
        chunks=[literal_project(text) for text in c['chunks']];alphabet=sorted(set(''.join(chunks)));assert alphabet==c['alphabet'] and X==[[text.count(ch) for ch in alphabet] for text in chunks] and c['B']==[[literal_project(text).count(ch) for ch in alphabet] for text in c['answers']]
    if time.monotonic()-start>600:raise TimeoutError('Qualification audit cap')
assert counts==dict(FINITE=4096,CONSTANT_CHUNKS=256);dump(out/'independent_audit.json',dict(all_complete=True,fixtures=16,finite_cases=4096,constant_controls=256,exhaustive_assignments_checked=assignments,no_elimination_producer_import=True,P1='PASS',P2='PASS',seconds=time.monotonic()-start));print(dict(counts=dict(counts),assignments=assignments))

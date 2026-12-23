from pathlib import Path
from dataclasses import asdict
import sys,time,itertools,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E413_unit_parse_relation import relation
from src.corpus.atomic_units import UnitMap
reg=load('data/metadata/E413_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E413/v1');assert not R.exists();R.mkdir(parents=True)
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E413_unit_parse_relation'));assert t.wasSuccessful() and t.testsRun==8;dump(R/'fixtures.json',dict(tests=8,failures=0,errors=0))
codewords=['0','1','00','01','10','11'];words=[''.join(p) for n in range(1,5) for p in itertools.product('01',repeat=n)];cases=[]
for mask in range(1,64):
    rules=[dict(code='ID'+str(i),spelling=w,source_line=i+1) for i,w in enumerate(codewords) if mask>>i&1]
    for word in words:cases.append(dict(case_id=len(cases),mask=mask,rules=rules,result=relation(word,rules)))
assert len(cases)==1890;savegz(R/'finite_cases.jsonl.gz',cases)
caprules=[dict(code='ID'+str(i),spelling=w,source_line=i+1) for i,w in enumerate(codewords)];controls=[]
for cap in range(1,6):
    controls.append(dict(kind='paths',cap=cap,rules=caprules,result=relation('010101',caprules,path_cap=cap)))
    controls.append(dict(kind='graph',cap=cap,rules=caprules,result=relation('010101',caprules,node_cap=cap)))
dump(R/'cap_controls.json',controls);sources=[]
for path in reg['sources']:
    mapper=UnitMap.read(path);rules=[asdict(z) for z in mapper.rules];allrules=[asdict(z) for z in mapper.all_rules];prefixes=[dict(short=a,long=b) for a in rules for b in rules if a['code']!=b['code'] and b['spelling'].startswith(a['spelling'])];graphs=[]
    for word in sorted({z['spelling'] for z in rules}|set(reg['queries']),key=lambda w:(len(w),w)):
        result=relation(word,rules);units,spans=mapper.encode(word);assert result['status']=='COMPLETE' and units in result['code_sequences'] and mapper.decode(units)==word
        graphs.append(dict(word=word,result=result,canonical_codes=units,canonical_spans=spans,canonical_roundtrip=mapper.decode(units),native_query=word in reg['queries']))
    ambiguous=[z for z in graphs if z['result']['exact_total_paths']>1];collision=ambiguous[0] if ambiguous else None
    source=dict(source=path,alphabet=mapper.alphabet,all_rules=allrules,scoped_rules=rules,excluded_rules=[z for z in allrules if z not in rules],prefix_pairs=prefixes,graphs=graphs,first_shortest_collision=collision,general_unique_decodability='FALSE_COLLISION_PROVED' if collision else 'UNKNOWN',source_code_convention_not_intrinsic_glyph_truth=True)
    sources.append(source);print(path,'scope',len(rules),'prefixpairs',len(prefixes),'collision',collision['word'] if collision else None,'native routes',[(z['word'],z['result']['exact_total_paths'],z['canonical_codes']) for z in graphs if z['native_query']],flush=True)
dump(R/'source_relations.json',sources)
assert time.perf_counter()-start<=180 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<=104857600
dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',finite_cases=1890,cap_controls=10,sources=2,native_queries=12,predictions=dict(U1='PENDING_AUDIT',U2='PASS' if all(any(z['word']=='in' and z['result']['exact_total_paths']>1 for z in s['graphs']) for s in sources) else 'FAIL',U3='PASS',U4='PASS',U5='PENDING_AUDIT'),seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file()),no_new_native_or_protected_values=True));print(load(R/'producer_summary.json'))

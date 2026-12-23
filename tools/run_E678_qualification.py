from pathlib import Path
import sys,random,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.supplied_context_lattice import build_lattice,source_projection_summary,match_literal_lattice
from src.statistics.answer_count_projection import project_string
from tools.E678_independent_supplied import oracle,projected,independent_match
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E678_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_supplied_context_lattice.py');assert suite.countTestCases()==18;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(678);cases=[];totalpaths=0;unknown=0
def fold(s):return project_string(s,'LETTER_LITERAL_FOLD_V1')
for i in range(2048):
    key={c:[dict(kind='LETTER_OR_CHUNK',value=rng.choice(['A','B','H','K','X','EN','SCH','SS','Ä'])) for j in range(rng.randrange(1,3))] for c in ['a','b','c']};key['s']=[dict(kind='SPACE_OUTPUT',value='SPACE')];key[':']=[dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT')]
    if i%3==0:key['c'].append(dict(kind='SPACE_OUTPUT',value='SPACE'))
    codes=[rng.choice(['a','b','c','s',':','u','A']) for j in range(rng.randrange(8))];lattice=build_lattice(codes,key);brute=oracle(codes,key);totalpaths+=len(brute['paths']);unknown+=int(brute['partial']);assert lattice['any_reachable_unknown']==brute['partial']
    for j,layer in enumerate(lattice['layers']):assert {(a['before'],a['after'],a['output'],a['unknown_reason']) for a in layer['arcs']}=={p[j] for p in brute['paths']}
    summary=source_projection_summary(lattice,fold)
    if brute['partial']:assert summary['status']=='ABSTAIN_PARTIAL'
    else:
        assert summary['status']=='ALL_REACHABLE_ARCS_LITERAL' and summary['literal_arc_paths']==len(brute['paths']);assert (summary['projected_uniqueness']=='SINGLETON')==(len(brute['strings'])==1);assert set(summary['witness_projected_strings'])<=brute['strings']
    targets=[''.join(rng.choice('abhkxensä') for _ in range(rng.randrange(9)))]
    if not brute['partial']:targets.append(sorted(brute['strings'])[0])
    checks=[]
    for target in targets:
        result=match_literal_lattice(lattice,target,fold);n,path=independent_match(lattice,target)
        if brute['partial']:assert n is None and result['status']=='ABSTAIN_PARTIAL'
        else:
            exact=sum(projected(''.join(st[2] for st in p))==target for p in brute['paths']);assert n==exact==result['matching_literal_paths'];assert bool(result['certificate'] is not None)==bool(exact)
            if result['certificate'] is not None:
                state='__UNKNOWN__';offset=0
                for layer,cert in zip(lattice['layers'],result['certificate'],strict=True):
                    arc=layer['arcs'][cert['arc_index']];assert arc['before']==state;out=fold(arc['output']);assert cert['target_interval']==[offset,offset+len(out)] and target[offset:offset+len(out)]==out;state=arc['after'];offset+=len(out)
                assert offset==len(target)
        checks.append(dict(target=target,result=result,independent_count=n))
    cases.append(dict(case=i,codes=codes,key=key,lattice=lattice,source_summary=summary,checks=checks,independent_path_count=len(brute['paths'])))
out=Path('results/E678/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',cases);dump(out/'summary.json',dict(all_complete=True,fixtures=18,cases=2048,exhaustive_paths=totalpaths,partial_cases=unknown,no_real_source_text_used=True));print(dict(cases=2048,paths=totalpaths,partial=unknown))

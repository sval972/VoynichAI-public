"""Direct key/word enumeration, no filter/compiler/search imports."""
from pathlib import Path
import sys,itertools,collections,time,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read,cuts
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_support_refutation_verifier import verify_refutation
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E650_'+n+'.json')['bindings'])
check_guard('E650_SOURCEFREE_FILTER_QUALIFICATION');out=Path('results/E650/v1/QUALIFICATION');s=load(out/'summary.json');start=time.monotonic();counts=collections.Counter();N=Q=C=proofs=0
for path in s['batches']:
    for c in read(path):
        spec=c['spec'];words=spec['plaintext_words'];units=spec['unit_inventory'];tables=c['compilation']['tables']
        # Independent full cut-vector coverage, not only an existence check.
        for gi,table in enumerate(tables):
            wanted={}
            for ri,raw in enumerate(spec['observed_option_groups'][gi]):
                for wi,w in enumerate(words):
                    for row in cuts(w,raw,2):wanted.setdefault(row,[]).append([ri,wi])
            actual={tuple(map(tuple,r['bindings'])):r['supports'] for r in table['rows']};assert actual==wanted
        keys=[dict(zip(units,v)) for v in itertools.permutations(['a','b','aa','ab','ba','bb'],len(units))]
        for q in c['queries']:
            hints=dict(q['anchors']);expected_indices=[[i for i,row in enumerate(t['rows']) if gi not in hints or any(pair[1]==hints[gi] for pair in row['supports'])] for gi,t in enumerate(tables)]
            expected_groups=[[t['rows'][i]['bindings'] for i in idx] for t,idx in zip(tables,expected_indices)]
            assert q['restricted']['retained_original_row_indices']==expected_indices and q['restricted']['groups']==expected_groups and q['restricted']['anchors']==q['anchors']
            valid=[]
            for key in keys:
                ok=True
                for gi,opts in enumerate(spec['observed_option_groups']):
                    indices=[hints[gi]] if gi in hints else range(len(words))
                    if not any(''.join(key[u] for u in words[wi]) in opts for wi in indices):ok=False;break
                table_ok=all(any(all(key[u]==v for u,v in row) for row in group) for group in expected_groups)
                assert ok==table_ok
                if ok:valid.append(key)
                C+=1
            r=q['result'];expected='POSSIBLE' if valid else 'IMPOSSIBLE';assert r['status']==expected and q['valid_full_keys']==len(valid);counts[expected]+=1
            if expected=='POSSIBLE':
                w=r['witness'];key=dict(w['bindings']);assert any(all(k[u]==v for u,v in key.items()) for k in valid)
                assert w['full_completion_count']==math.perm(6-len(key),len(units)-len(key)) and len(w['chosen_input_row_indices'])==2
                for gi,i in enumerate(w['chosen_input_row_indices']):assert all(key.get(u)==v for u,v in expected_groups[gi][i])
            else:
                v=verify_refutation(units,['a','b'],expected_groups,r['refutation'],max_codeword_length=2);assert v['status']=='VERIFIED';proofs+=1
            Q+=1
        N+=1
    assert time.monotonic()-start<1200
assert N==s['cases']==768 and Q==s['queries']==3072 and C==s['full_key_query_comparisons']==159744 and dict(counts)==s['counts']
dump(out/'independent_qualification_audit.json',dict(status='pass_direct_forward_keys_and_complete_cuts',all_complete=True,cases=N,queries=Q,full_key_query_comparisons=C,counts=dict(counts),negative_proofs=proofs,fixtures=s['fixtures'],no_filter_compiler_or_solver_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',cases=N,queries=Q))

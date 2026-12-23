from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E660_independent_powers import power,edge,verify_feature_matching,verify_feature_coverage
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E660_'+n+'.json')['bindings'])
check_guard('E660_WORD_POWER_QUALIFICATION')
out=Path('results/E660/v1/QUALIFICATION');words=[''.join(w) for n in range(1,9) for w in itertools.product('ab',repeat=n)]
rows=read(out/'binary_powers.jsonl.gz');assert [r['word'] for r in rows]==words
for r in rows:assert r['result']==power(r['word'])
codes=['a','b','aa','ab','ba','bb'];seen=set()
for c in read(out/'morphism_equations.jsonl.gz'):
    w=c['word'];a,b=c['codes'];k=(w,a,b);assert k not in seen;seen.add(k);raw=''.join(a if ch=='a' else b for ch in w);assert c['raw']==raw and c['result']==power(raw)
    x=power(w);y=power(raw);assert edge((y['length'],y['maximal_exponent']),(x['length'],x['maximal_exponent']),2,'PLAIN_TO_NATIVE') and edge((x['length'],x['maximal_exponent']),(y['length'],y['maximal_exponent']),2,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS')
assert seen=={(w,a,b) for w in words for a,b in itertools.product(codes,repeat=2)}
features=[(1,1),(2,1),(2,2)];ms=[tuple(xs) for n in range(5) for xs in itertools.combinations_with_replacement(features,n)];expected={(a,b,L) for a in ms for b in ms for L in [1,2,4]};got=set();checks=0
for c in read(out/'feature_cases.jsonl.gz'):
    ts=[tuple(x) for x in c['target_features']];ss=[tuple(x) for x in c['source_features']];L=c['L'];k=(tuple(ts),tuple(ss),L);assert k not in got;got.add(k);th=dict(collections.Counter(ts));sh=dict(collections.Counter(ss))
    for field,direction in [('encoder','PLAIN_TO_NATIVE'),('decoder_UD','NATIVE_TO_PLAIN_WITH_UD')]:
        r=c[field];verify_feature_matching(th,sh,L,direction,r);best=0;found=False
        for n in range(min(len(ts),len(ss)),-1,-1):
            for ti in itertools.combinations(range(len(ts)),n):
                for si in itertools.permutations(range(len(ss)),n):
                    checks+=1
                    if all(edge(ts[i],ss[j],L,direction) for i,j in zip(ti,si)):best=n;found=True;break
                if found:break
            if found:break
        assert r['maximum_matched_types']==best
    verify_feature_coverage(th,sh,L,c['decoder_collisions'])
assert got==expected
s=load(out/'summary.json');assert s['all_complete'] and s['fixtures']==13 and s['binary_words']==510 and s['morphism_equations']==18360 and s['matching_questions']==7350 and s['coverage_questions']==3675
dump(out/'independent_qualification_audit.json',dict(all_complete=True,status='pass_literal_roots_morphisms_and_feature_assignments',fixtures=13,binary_words=510,morphism_equations=18360,matching_questions=7350,coverage_questions=3675,independent_assignment_checks=checks,no_producer_import=True));print(dict(status='AUDITED',morphisms=18360))


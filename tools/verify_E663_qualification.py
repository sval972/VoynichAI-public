from pathlib import Path
import sys,itertools,random,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_OBSERVED_CRIB_QUALIFICATION')
unitwords=[list(w) for n in range(1,4) for w in itertools.product([0,1],repeat=n)];texts=[''.join(w) for n in range(1,5) for w in itertools.product('ab',repeat=n)]
rng=random.Random(663);two=[([rng.choice(unitwords),rng.choice(unitwords)],[rng.choice(texts),rng.choice(texts)]) for _ in range(128)]
expected=[(L,ws,ts) for L in [1,2,4] for ws,ts in ([([w],[text]) for w in unitwords for text in texts]+two)];rows=read('results/E663/v1/QUALIFICATION/all_questions.jsonl.gz');assert len(rows)==1644;N=0;fullchecks=0;counts=collections.Counter()
for i,(c,(L,ws,ts)) in enumerate(zip(rows,expected,strict=True)):
    assert c['case_id']==f'Q{i:04}' and c['L']==L and c['encoded']==ws and c['plaintext']==ts
    domain=[''.join(v) for n in range(1,L+1) for v in itertools.product('ab',repeat=n)];obs=sorted({u for w in ws for u in w});restrictions=set();fullmatches=0
    for a,b in itertools.permutations(domain,2):
        key={0:a,1:b};fullchecks+=1
        if all(''.join(key[u] for u in w)==text for w,text in zip(ws,ts)):
            fullmatches+=1;restrictions.add(tuple((u,key[u]) for u in obs))
    r=c['result'];actual={tuple(map(tuple,x)) for x in r['solutions']};assert r['status']=='COMPLETE' and actual==restrictions and len(actual)==len(r['solutions']) and r['solutions_found']==len(actual) and r['observed_units']==obs and r['unobserved_units']==[u for u in [0,1] if u not in obs]
    assert r['domain_codewords']==len(domain) and r['original_inventory_size']==2 and not r['global_capacity_excluded'] and r['full_completions_per_observed_restriction']==math.perm(len(domain)-len(obs),2-len(obs)) and r['complete_full_key_count']==fullmatches
    common=None if not actual else [[u,v] for u,v in sorted(next(iter(actual))) if all(dict(x)[u]==v for x in actual)]
    assert r['common_observed_bindings']==common and r['first_map']==(r['solutions'][0] if actual else None) and r['no_unused_unit_assignments_or_UD_assumed']
    counts['POSITIVE' if actual else 'NEGATIVE']+=1;N+=1
assert N==1644 and load('results/E663/v1/QUALIFICATION/summary.json')['fixtures']==12
dump(Path('results/E663/v1/QUALIFICATION/independent_qualification_audit.json'),dict(all_complete=True,status='pass_all_full_key_restrictions_and_completion_counts',fixtures=12,questions=N,full_keys_checked=fullchecks,counts=dict(counts),no_producer_import=True));print(dict(questions=N,full_keys_checked=fullchecks))


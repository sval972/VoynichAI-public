from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E662_'+n+'.json')['bindings'])
check_guard('E662_COMPOSITE_SIGN_QUALIFICATION')
rows=read('results/E662/v1/QUALIFICATION/all_roundtrips.jsonl.gz');words=[''.join(w) for n in range(1,9) for w in itertools.product('ab',repeat=n)];assert [c['mask'] for c in rows]==list(range(16));N=0;aliases=0
for c in rows:
    key=dict(c['bindings']);inverse={v:u for u,v in key.items()};expectedvalues=['a','b']+[v for i,v in enumerate(['aa','ab','ba','bb']) if c['mask']&(1<<i)]
    assert c['bindings']==[[i,v] for i,v in enumerate(expectedvalues)] and [r['word'] for r in c['words']]==words
    expectedaliases=[dict(composite_units=[u],single_units=[inverse[ch] for ch in v],plaintext=v,distinct_native_sequences=True) for u,v in key.items() if len(v)>1];assert c['aliases']==expectedaliases;aliases+=len(expectedaliases)
    for r in c['words']:
        w=r['word'];i=0;units=[]
        while i<len(w):
            eligible=[v for v in inverse if w.startswith(v,i)];best=sorted(eligible,key=lambda x:(-len(x),x))[0];units.append(inverse[best]);i+=len(best)
        assert r['encoding']==dict(status='DEFINED',unknown_characters=[],canonical_units=units,single_units=[inverse[ch] for ch in w])
        assert ''.join(key[u] for u in units)==w;N+=1
assert N==8160
s=load('results/E662/v1/QUALIFICATION/summary.json');assert s['all_complete'] and s['fixtures']==13
dump(Path('results/E662/v1/QUALIFICATION/independent_qualification_audit.json'),dict(all_complete=True,status='pass_all_canonical_and_alias_encodings',fixtures=13,roundtrips=8160,alias_certificates=aliases,no_producer_import=True));print(dict(roundtrips=N,aliases=aliases))


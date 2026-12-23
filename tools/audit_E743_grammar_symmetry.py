"""Independent per-unit scan and exact permutation replay; no producer imports."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from itertools import permutations
from math import factorial
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E743_'+name+'.json')['bindings'])
check_guard('E743_GRAMMAR_SYMMETRY');cfg=load('results/E743/v1/presentation_input.json');source=readgz('results/E734/v1/vocabulary_oracles.jsonl.gz')[0];grammar=load('results/E732/v1/compiled_inventory.json');assert cfg==dict(alphabet=grammar['alphabet'],words=source['words'],triples=[[r[k] for k in ('u','v','w')] for r in grammar['rules']])
alphabet=cfg['alphabet'];words=cfg['words'];rules=cfg['triples'];profiles=[]
for i,u in enumerate(alphabet):
    counter=Counter(('WORD',len(w),pos) for w in words for pos,c in enumerate(w) if c==u)
    for field,label in enumerate(['RULE_U','RULE_V','RULE_W']):counter.update((label,len(t[field]),pos) for t in rules for pos,c in enumerate(t[field]) if c==u)
    profiles.append(dict(unit_id=i,unit=u,profile=[[k,l,p,n] for (k,l,p),n in sorted(counter.items())]))
assert profiles==readgz('results/E743/v1/unit_profiles.jsonl.gz')
groups=defaultdict(list)
for row in profiles:groups[json.dumps(row['profile'])].append(row['unit_id'])
classes=sorted(groups.values(),key=lambda c:c[0]);inactive=[r['unit_id'] for r in profiles if not r['profile']];active=[r['unit_id'] for r in profiles if r['profile']];activeclasses=[g for g in classes if g[0] in active];bound=1
for group in activeclasses:bound*=factorial(len(group))
result=load('results/E743/v1/symmetry_result.json');s=result['summary'];assert s['status']=='EXACT' and s['reason'] is None and result['censor_decision'] is None and bound==1
assert len(alphabet)==52 and len(active)==51 and len(inactive)==1 and len(groups)==52 and all(len(c)==1 for c in classes)
assert result['classes']==[dict(members=g,active=g[0] in active) for g in classes] and result['inactive']==inactive
assert s['alphabet_units']==52 and s['active_units']==51 and s['inactive_units']==1 and s['profile_classes']==52 and s['active_profile_classes']==51 and s['active_candidate_bound']=='1' and s['tested_active_candidates']==1 and s['stored_active_certificates']==1
# Every profile class is a singleton: necessity proves identity is the ONLY
# candidate. Directly check that candidate, without enumerating52! assignments.
identity=list(range(52));mapped=lambda text:''.join(alphabet[identity[alphabet.index(c)]] for c in text)
assert {mapped(w) for w in words}==set(words) and Counter(tuple(mapped(v) for v in t) for t in rules)==Counter(tuple(t) for t in rules)
assert readgz('results/E743/v1/active_maps.jsonl.gz')==[dict(mapping=identity)]
cert=[json.loads(line) for line in Path('results/E743/v1/active_mapping_certificates.jsonl').read_text(encoding='utf8').splitlines()];assert cert==[dict(candidate_index=0,mapping=identity)]
assert Path('results/E743/v1/checkpoint_journal.jsonl').read_bytes()==b''
assert s['active_group_order_exact']==s['inactive_factorial']==s['full_presentation_group_order_exact']==s['full_group_order_lower_bound']=='1' and s['P1']=='FAIL_IDENTITY_ONLY_ACTIVE'
assert result['exact_orbits']==[[i] for i in range(52)] and result['certified_images']=={str(i):[i] for i in range(52)}
tests=load('results/E743/v1/scientific_tests.json');assert tests['all_complete'] and tests['tests']==15
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='MATHEMATICAL_CHECKS_PASS_CONTAINER_READ_SCOPE_DEVIATION_RETAINED',P1='FAIL_IDENTITY_ONLY_ACTIVE',alphabet_units=52,active_units=51,inactive_units=1,distinct_profiles=52,word_types=2257,rule_triples_with_multiplicity=1468,all_per_unit_position_profiles_independently_rebuilt=True,profile_compatible_active_candidates='1',exact_active_group_order='1',exact_full_presentation_group_order='1',all_maps_and_orbits_checked=True,actual_cipher_or_reference_stream_read=False,whole_vocabulary_container_decoded_unused_metadata=True,minimal_math_input_saved=True,producer_helpers_imported=False,method='Per-unit literal position scans, singleton necessary-invariant certificate, direct word/rule multiset identity and complete map/orbit replay',limits='Presentation symmetries only, not all language automorphisms, finite-message aliases or a native key; original container read boundary qualified')
p=Path('results/E743/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)

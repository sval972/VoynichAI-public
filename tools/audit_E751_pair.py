from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,copy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E751_'+name+'.json')['bindings'])
check_guard('E751_FROZEN_PAIR_DIAGNOSTIC')
def validate(cfg,entry):
    alphabet=cfg['plaintext_alphabet'];cipher=cfg['ciphertext'];key=entry['mapping'];w=entry['witness'];rules={r['id']:r for r in [dict(id='ID',u='',v='',w='')]+cfg['rules']};assert len(key)==max(cipher)+1 and len(set(key))==len(key)
    pos=0;pending='';cover=[];steps=[];out='';bounds=set()
    assert len(w['words'])==len(w['rule_ids'])==len(w['emissions'])==len(w['cipher_spans'])
    for j,(word,rid,piece,span) in enumerate(zip(w['words'],w['rule_ids'],w['emissions'],w['cipher_spans'])):
        r=rules[rid];length=len(word)-len(pending)-len(r['u']);assert word in cfg['words'] and length>=0;mid=word[len(pending):len(pending)+length];assert word==pending+mid+r['u'] and piece==mid+r['w'] and span==[pos,pos+len(piece)];end=pos+len(piece);assert (end,int(not r['v']))>(pos,int(not pending))
        steps.append(dict(step=j,word=word,rule_id=rid,emission=piece,span=span,source_word_units=len(word),emitted_units=len(piece),identity_rule=rid=='ID',zero_emission=not piece));cover += [dict(step=j,offset=k) for k in range(len(piece))]
        if piece and 0<end<len(cipher):bounds.add(end)
        pos=end;pending=r['v'];out+=piece
    assert not pending and out==w['output']==''.join(alphabet[key[c]] for c in cipher) and pos==len(cipher)
    summary=dict(steps=len(steps),ID_steps=sum(s['rule_id']=='ID' for s in steps),nonID_steps=sum(s['rule_id']!='ID' for s in steps),zero_emission_steps=sum(len(s['emission'])==0 for s in steps),positive_emission_steps=sum(len(s['emission'])>0 for s in steps),source_word_units=sum(len(s['word']) for s in steps),emitted_units=pos,unique_internal_emission_ends=len(bounds))
    return dict(steps=steps,positions=cover,boundaries=sorted(bounds),summary=summary)
# Independent literal fixtures include a valid pending-prefix zero ID step.
toy=dict(plaintext_alphabet=list('ab'),ciphertext=[0,1],words=['a','b'],rules=[dict(id='R',u='a',v='a',w='a')]);entry=dict(mapping=[0,1],witness=dict(words=['a','a','b'],rule_ids=['R','ID','ID'],emissions=['a','','b'],cipher_spans=[[0,1],[1,1],[1,2]],output='ab'));assert validate(toy,entry)['summary']['zero_emission_steps']==1
bad=copy.deepcopy(entry);bad['witness']['rule_ids'][1]='R'
try:validate(toy,bad)
except AssertionError:pass
else:raise AssertionError('Invalid overlapping/non-emitting non-ID fixture accepted')
repeat=dict(plaintext_alphabet=['a'],ciphertext=[0,0],words=['a'],rules=[]);ee=dict(mapping=[0],witness=dict(words=['a','a'],rule_ids=['ID','ID'],emissions=['a','a'],cipher_spans=[[0,1],[1,2]],output='aa'));assert validate(repeat,ee)['summary']['emitted_units']==2
cfg=load('data/processed/E749/search_input.json');ref=readgz('results/E749/v1/known/accepted_keys.jsonl.gz')[0];candidate=readgz('results/E749/v1/unknown/accepted_key.jsonl.gz')[0];saved=readgz('results/E751/v1/pair_diagnostic.jsonl.gz')[0];summary=load('results/E751/v1/summary.json');alphabet=cfg['plaintext_alphabet'];cipher=cfg['ciphertext'];left=validate(cfg,ref);right=validate(cfg,candidate)
assert saved['reference']==left and saved['candidate']==right
# Rebuild each global unit profile by separate literal position scans.
profiles=[]
for u in alphabet:
    counts=Counter()
    for word in cfg['words']:
        for pos,v in enumerate(word):
            if v==u:counts['WORD',len(word),pos]+=1
    for rule in cfg['rules']:
        for field,name in (('u','RULE_U'),('v','RULE_V'),('w','RULE_W')):
            for pos,v in enumerate(rule[field]):
                if v==u:counts[name,len(rule[field]),pos]+=1
    profiles.append([[kind,length,pos,count] for (kind,length,pos),count in sorted(counts.items())])
oldprofiles=readgz('results/E743/v1/unit_profiles.jsonl.gz');assert len(profiles)==len(oldprofiles)==52
for j,r in enumerate(oldprofiles):assert r['unit_id']==j and r['unit']==alphabet[j] and r['profile']==profiles[j]
assert len({str(p) for p in profiles})==52
labels=[];positions=[]
for c in range(max(cipher)+1):
    a=ref['mapping'][c];b=candidate['mapping'][c];where=[j for j,x in enumerate(cipher) if x==c];labels.append(dict(label=c,reference_unit_id=a,candidate_unit_id=b,positions=where,occurrences=len(where),same=a==b,global_profile_equal=profiles[a]==profiles[b]))
for j,c in enumerate(cipher):positions.append(dict(position=j,label=c,reference_unit_id=ref['mapping'][c],candidate_unit_id=candidate['mapping'][c],same=ref['mapping'][c]==candidate['mapping'][c],reference=left['positions'][j],candidate=right['positions'][j]))
assert saved['labels']==labels and saved['positions']==positions
runs=[];remaining={j for j,r in enumerate(positions) if r['same']}
while remaining:
    first=min(remaining);end=first
    while end in remaining:remaining.remove(end);end+=1
    runs.append([first,end])
assert saved['agreement_runs']==runs
shared=sorted(set(left['boundaries'])&set(right['boundaries']));union=sorted(set(left['boundaries'])|set(right['boundaries']));assert saved['shared_boundaries']==shared and saved['union_boundaries']==union
changed=sum(a!=b for a,b in zip(ref['mapping'],candidate['mapping']));different=sum(ref['mapping'][c]!=candidate['mapping'][c] for c in cipher);profileconflicts=sum(not r['global_profile_equal'] for r in labels if not r['same'])
expected=dict(visible_labels=len(labels),positions=len(cipher),differing_labels=changed,agreeing_labels=len(labels)-changed,differing_positions=different,agreeing_positions=len(cipher)-different,profile_conflicts_on_differing_labels=profileconflicts,reference_path=left['summary'],candidate_path=right['summary'],shared_internal_emission_ends=len(shared),union_internal_emission_ends=len(union),P1=2*changed>len(labels) and 2*different>len(cipher),P2=changed>0 and profileconflicts==changed,not_all_keys_or_paths=True,no_causal_solver_preference_claim=True)
assert saved['summary']==expected and all(summary[k]==v for k,v in expected.items())
assert load('results/E751/v1/scientific_tests.json')['all_complete'] and load('results/E751/v1/scientific_tests.json')['tests']==10
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS' if expected['P1'] else 'FAIL',P2='PASS' if expected['P2'] else 'FAIL',descriptive_fixtures=10,independent_literal_certificate_fixtures=3,labels_checked=len(labels),positions_checked=len(cipher),unit_profiles_independently_rebuilt=52,reference_steps_checked=len(left['steps']),candidate_steps_checked=len(right['steps']),agreement_runs_checked=len(runs),differing_labels=changed,differing_positions=different,profile_conflicts=profileconflicts,all_emission_boundaries_checked=True,producer_diagnostic_helpers_imported=False,no_new_search_or_corpus=True,one_witness_per_key_not_all_derivations=True,no_native_or_causal_claim=True)
p=Path('results/E751/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)

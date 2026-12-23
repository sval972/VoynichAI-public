"""Independent root enumeration, not a search; imports no producer functions."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from math import factorial
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','code_freeze_v2','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E736_'+name+'.json')['bindings'])
for tag in ['E736_ROOT_DIAGNOSTIC','E736_ROOT_DIAGNOSTIC_V2']:check_guard(tag)
cfg=load('data/processed/E735/search_input.json');truth=load('results/E735/v1/reference_truth.json');g=readgz('results/E735/v1/unknown/graph.jsonl.gz')[0];known=readgz('results/E735/v1/known/accepted_keys.jsonl.gz')[0]['witness']
rules=sorted([dict(id='ID',u='',v='',w='')]+cfg['rules'],key=lambda r:r['id']);words=sorted(cfg['words']);prefixes=[p for p in sorted({''}|{r['v'] for r in rules}) if any(w.startswith(p) for w in words)]
records=[];h=hashlib.sha256()
for p in prefixes:
    for w in words:
        if not w.startswith(p):continue
        for r in rules:
            middlelength=len(w)-len(p)-len(r['u'])
            if middlelength<0 or r['v'] not in prefixes:continue
            middle=w[len(p):len(p)+middlelength]
            if p+middle+r['u']!=w:continue
            rec=dict(incoming_prefix=p,word=w,rule_id=r['id'],emission=middle+r['w'],outgoing_prefix=r['v']);records.append(rec);h.update((json.dumps(rec,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode())
assert len(records)==51902 and h.hexdigest()==load('results/E736/v2/compiler_receipt.json')['transition_sha256']
def distance(s):
    return tuple(0 if s[i] not in s[:i] else i-max(j for j in range(i) if s[j]==s[i]) for i in range(len(s)))
cipher=cfg['ciphertext'];alphabet=cfg['plaintext_alphabet'];visible=len(set(cipher));retained={e['record'] for e in g['edges'][0]};expected=[]
for idx,r in enumerate(records):
    emission=r['emission'];width=len(emission)
    if r['incoming_prefix'] or width==0 or width>len(cipher) or distance(emission)!=distance(cipher[:width]):continue
    mapping=[alphabet.index(emission[cipher.index(c)]) if c in cipher[:width] else -1 for c in range(visible)]
    bound=len(set(cipher[:width]));remaining=factorial(len(alphabet)-bound)//factorial(len(alphabet)-visible)
    expected.append(dict(record=idx,word=r['word'],rule_id=r['rule_id'],emission=emission,width=width,outgoing_prefix=r['outgoing_prefix'],mapping=mapping,bound_labels=bound,terminal=width==len(cipher) and not r['outgoing_prefix'],retained=idx in retained,reference_map_consistent=all(v==-1 or truth['reference_visible_key'][c]==v for c,v in enumerate(mapping)),known_successful_first_edge=r['word']==known['words'][0] and r['rule_id']==known['rule_ids'][0] and emission==known['emissions'][0],raw_injective_key_completions=str(remaining)))
expected.sort(key=lambda r:(-r['width'],r['word'],r['rule_id']))
for i,r in enumerate(expected):r['ordinal']=i
rows=readgz('results/E736/v2/root_records.jsonl.gz');assert rows==expected
v1=readgz('results/E736/v1/root_records.jsonl.gz');assert {r['record']:{k:v for k,v in r.items() if k!='ordinal'} for r in v1}=={r['record']:{k:v for k,v in r.items() if k!='ordinal'} for r in rows}
assert [r['record'] for r in rows if r['retained']]==[e['record'] for e in g['edges'][0]]
s=load('results/E736/v2/summary.json');c=s['counts'];children={(r['width'],r['outgoing_prefix'],tuple(r['mapping'])):r for r in rows if not r['terminal']};retainedstates={json.dumps(st) for st in g['states'][1:]}
assert len(children)==c['distinct_child_states']==10778
assert len(rows)==c['labelled_root_edges']==11045 and c['terminal_edges']==0 and sum(r['retained'] for r in rows)==c['retained_edges']==10222
assert c['omitted_edges']==823 and c['retained_distinct_child_states']==len(retainedstates)==9999 and c['omitted_distinct_child_states']==779 and c['duplicate_nonterminal_labelled_edges']==267
assert c['reference_consistent_edges']==sum(r['reference_map_consistent'] for r in rows)==1 and c['retained_reference_consistent_edges']==sum(r['reference_map_consistent'] and r['retained'] for r in rows)==1
assert c['known_successful_first_edges']==sum(r['known_successful_first_edge'] for r in rows)==1 and c['retained_known_successful_first_edges']==1
hist={}
for width in sorted({r['width'] for r in rows},reverse=True):
    part=[r for r in rows if r['width']==width];hist[str(width)]=dict(edges=len(part),retained=sum(r['retained'] for r in part),reference_consistent=sum(r['reference_map_consistent'] for r in part),known_first=sum(r['known_successful_first_edge'] for r in part))
assert hist==s['by_emitted_length'] and {str(k):v for k,v in Counter(r['bound_labels'] for r in children.values()).items()}==s['unique_children_by_bound_labels']
assert s['P1'] is True and s['P2'] is True and s['P3'] is False
knownrow=[r for r in rows if r['known_successful_first_edge']][0];assert knownrow['ordinal']==6014 and knownrow['width']==5 and knownrow['bound_labels']==5 and knownrow['retained']
assert s['known_first_edge_details']==[{k:knownrow[k] for k in ['ordinal','record','width','bound_labels','retained','outgoing_prefix']}]
assert load('results/E736/v2/scientific_tests.json')['all_complete'] and load('results/E736/v2/scientific_tests.json')['tests']==12
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS',P2='PASS',P3='FAIL_KNOWN_SUCCESSFUL_EDGE_WAS_RETAINED',compiler_records=51902,all_root_records_checked=len(rows),all_partial_key_completions_checked=True,distinct_root_children=10778,known_edge_ordinal=6014,known_edge_retained=True,v1_ordering_failure_preserved=True,v1_v2_nonordinal_fields_identical=True,producer_helpers_imported=False,no_child_search_performed=True,no_key_recovery_claim=True,method='Independent source compiler, repeat-distance matching, first-occurrence inverse assignment and factorial domain sizes; full row/histogram/retained-state audit')
p=Path('results/E736/v2/independent_audit.json');assert not p.exists();dump(p,out);print(out)

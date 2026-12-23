"""Independent literal path products, graph masks and full matching references."""
from pathlib import Path
from datetime import datetime,timezone
from itertools import permutations
from collections import deque
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E744_'+name+'.json')['bindings'])
check_guard('E744_SOUND_DOMAIN_QUALIFICATION');rows=readgz('results/E744/v1/qualification_cases.jsonl.gz');assert [r['case']['id'] for r in rows]==list('ABCDEFGHI')
copyreceipt=load('data/metadata/E744_solver_copy_receipt.json');text=Path(copyreceipt['source']).read_text(encoding='utf8');assert sha(copyreceipt['source'])==copyreceipt['source_sha256']
for change in copyreceipt['replacements']:assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
assert text==Path(copyreceipt['derived']).read_text(encoding='utf8') and sha(copyreceipt['derived'])==copyreceipt['derived_sha256']
def direct_analyses(c,target):
    rules=[dict(id='ID',u='',v='',w='')]+c['rules'];total=0
    def walk(pending,emitted,pathlength):
        nonlocal total
        assert pathlength<=2*len(target)+2
        for word in c['words']:
            for rule in rules:
                middlelen=len(word)-len(pending)-len(rule['u'])
                if middlelen<0:continue
                mid=word[len(pending):len(pending)+middlelen]
                if word!=pending+mid+rule['u']:continue
                output=emitted+mid+rule['w']
                if not target.startswith(output):continue
                if len(output)==len(target) and not rule['v']:total+=1
                else:walk(rule['v'],output,pathlength+1)
    walk('','',0);return total
def compile_records(c):
    rules=sorted([dict(id='ID',u='',v='',w='')]+c['rules'],key=lambda r:r['id']);prefixes=sorted({''}|{r['v'] for r in rules if any(w.startswith(r['v']) for w in c['words'])});records=[]
    for p in prefixes:
        for w in sorted(c['words']):
            for r in rules:
                if r['v'] not in prefixes:continue
                n=len(w)-len(p)-len(r['u'])
                if n<0:continue
                m=w[len(p):len(p)+n]
                if w==p+m+r['u']:records.append(dict(incoming_prefix=p,word=w,rule_id=r['id'],emission=m+r['w'],outgoing_prefix=r['v']))
    return records,prefixes
def assignments(c,r,pos,domains):
    cipher=c['ciphertext'];s=r['emission']
    if pos+len(s)>len(cipher):return None
    labels=cipher[pos:pos+len(s)]
    if any((labels[i]==labels[j])!=(s[i]==s[j]) for i in range(len(s)) for j in range(len(s))):return None
    pairs={label:c['alphabet'].index(char) for label,char in zip(labels,s)}
    return sorted([label,value] for label,value in pairs.items()) if all(v in domains[k] for k,v in pairs.items()) else None
graphstates=graphedges=graphs=0;testedkeys=0;validkeys=0;witnesses=0
for row in rows:
    c=row['case'];records,prefixes=compile_records(c);assert records==row['compiler_records'];cipher=c['ciphertext'];m=max(cipher)+1;domain=[list(range(len(c['alphabet']))) for _ in range(m)];reference={}
    for key in permutations(range(len(c['alphabet'])),m):
        testedkeys+=1;target=''.join(c['alphabet'][key[x]] for x in cipher);count=direct_analyses(c,target)
        if count:reference[tuple(key)]=str(count);validkeys+=1
    assert row['reference']==[dict(mapping=list(k),labelled_count=v) for k,v in reference.items()]
    lastgraph=None;lastgraphdomains=None
    for step in row['propagation']['steps']:
        if step['kind']=='GRAPH':
            assert step['domains']==domain;g=step['graph'];lastgraph=g;lastgraphdomains=[list(d) for d in domain];assert g['complete']
            back={}
            def viable(pos,p):
                if (pos,p) in back:return back[pos,p]
                yes=False
                for r in records:
                    if r['incoming_prefix']!=p or assignments(c,r,pos,domain) is None:continue
                    end=pos+len(r['emission']);q=r['outgoing_prefix']
                    if (end==len(cipher) and not q) or viable(end,q):yes=True;break
                back[pos,p]=yes;return yes
            for pos in range(len(cipher)+1):
                for p in prefixes:viable(pos,p)
            assert {(p,s):v for p,s,v in g['backward_cells']}==back and g['root_viable']==back[0,'']
            states=g['states'];edges=g['edges'];assert len(states)==len(edges)==len(g['expanded']) and all(g['expanded']);stateids={tuple(s):i for i,s in enumerate(states)};assert len(stateids)==len(states)
            if not g['root_viable']:assert not states and not edges
            else:
                assert states[0]==[0,''];reachable={0};todo=[0]
                for i,(pos,p) in enumerate(states):
                    expected=[]
                    for idx,r in enumerate(records):
                        if r['incoming_prefix']!=p:continue
                        pairs=assignments(c,r,pos,domain)
                        if pairs is None:continue
                        end=pos+len(r['emission']);q=r['outgoing_prefix'];terminal=end==len(cipher) and not q
                        if not terminal and not back[end,q]:continue
                        to=None if terminal else stateids[end,q];expected.append(dict(record=idx,to=to,end=end,assignments=pairs))
                    assert sorted(g['edges'][i],key=lambda e:e['record'])==sorted(expected,key=lambda e:e['record'])
                while todo:
                    i=todo.pop()
                    for e in edges[i]:
                        if e['to'] is not None and e['to'] not in reachable:reachable.add(e['to']);todo.append(e['to'])
                assert reachable==set(range(len(states)))
            assert g['edge_count']==sum(map(len,edges));graphs+=1;graphstates+=len(states);graphedges+=g['edge_count']
        elif step['kind']=='OCCURRENCE_SUPPORT':
            assert step['domains_in']==domain;support=[set() for _ in cipher]
            for i,es in enumerate(lastgraph['edges']):
                pos,p=lastgraph['states'][i]
                for e in es:
                    for j,char in enumerate(records[e['record']]['emission']):support[pos+j].add(c['alphabet'].index(char))
            assert [sorted(s) for s in support]==step['position_support'];new=[set(d) for d in domain]
            for pos,label in enumerate(cipher):new[label]&=support[pos]
            domain=[sorted(d) for d in new];assert step['domains_out']==domain
        else:
            assert step['kind']=='INJECTIVITY' and step['domains_in']==domain
            matchings=[p for p in permutations(range(len(c['alphabet'])),m) if all(v in domain[j] for j,v in enumerate(p))]
            assert step['has_matching']==bool(matchings)
            if matchings:
                expectedprobes=[dict(label=j,value=v,supported=any(p[j]==v for p in matchings)) for j,d in enumerate(domain) for v in d];assert step['probes']==expectedprobes;domain=[sorted({p[j] for p in matchings}) for j in range(m)]
            else:assert step['probes']==[]
            assert step['domains_out']==domain
        for key in reference:assert all(v in domain[j] for j,v in enumerate(key))
    prop=row['propagation'];assert prop['domains']==domain and prop['last_complete_graph']==lastgraph and prop['status'] in ('FIXPOINT','NO_KEY') and prop['nonempty_domains_not_solution'] and prop['key_count_not_computed']
    if prop['status']=='FIXPOINT':assert domain==lastgraphdomains
    else:assert not reference
    for arm in ('baseline','filtered'):
        a=row[arm];assert a['summary']['status']=='EXACT' and {tuple(k['mapping']):k['derivation_count_in_retained_graph'] for k in a['accepted_keys']}==reference
        assert a['summary']['exact_key_count']==len(reference) and int(a['summary']['exact_analysis_count'])==sum(map(int,reference.values()))
        byid={r['id']:r for r in [dict(id='ID',u='',v='',w='')]+c['rules']}
        for keyrow in a['accepted_keys']:
            key=keyrow['mapping'];w=keyrow['witness'];pending='';emitted='';spans=[]
            for word,rid,piece in zip(w['words'],w['rule_ids'],w['emissions']):
                r=byid[rid];n=len(word)-len(pending)-len(r['u']);assert word in c['words'] and n>=0;middle=word[len(pending):len(pending)+n];assert word==pending+middle+r['u'] and piece==middle+r['w'];spans.append([len(emitted),len(emitted)+len(piece)]);emitted+=piece;pending=r['v']
            assert not pending and emitted==w['output']==''.join(c['alphabet'][key[x]] for x in cipher) and spans==w['cipher_spans'];witnesses+=1
assert testedkeys==35 and validkeys==12
assert rows[-1]['propagation']['status']=='FIXPOINT' and rows[-1]['propagation']['domains']==[[0,1,2]]*3 and not rows[-1]['reference']
censors=readgz('results/E744/v1/intentional_censors.jsonl.gz');assert len(censors)==4
for row in censors:
    r=row['result'];assert r['status']=='CENSORED' and r['domains']==[[0,1,2]] and row['edge_filter_is_none'] and r['last_complete_graph'] is None
    assert r['reason']=={'CELL':'BACKWARD_CELL_CAP','EDGE':'RELAXED_EDGE_CAP','PASS':'PASS_CAP','TIME':'TIME_CAP'}[row['cap']]
assert load('results/E744/v1/scientific_tests.json')['all_complete'];summary=load('results/E744/v1/summary.json');assert summary['registered_cases']==9 and summary['fixtures']==14 and summary['P1'] and summary['P2']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS',P2='PASS',scientific_fixtures=14,registered_cases=9,full_injective_assignments_checked=35,valid_reference_keys=12,complete_relaxed_graphs_checked=graphs,relaxed_states_checked=graphstates,relaxed_edges_checked=graphedges,full_key_witnesses_checked=witnesses,intentional_censors_checked=4,all_stage_domains_sound=True,complete_filtered_and_baseline_keysets_equal_reference=True,source_copy_diff_exact=True,original_solver_unchanged=True,producer_pruner_search_helpers_imported=False,natural_or_native_inputs=False,limits='Source-free necessary-domain qualification, not key recovery benchmark or language/meaning inference')
p=Path('results/E744/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)

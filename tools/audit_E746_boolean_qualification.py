"""Independent clause semantics, exhaustive tiny references and proof verifier."""
from pathlib import Path
from datetime import datetime,timezone
from itertools import permutations,combinations
from collections import Counter,defaultdict
from functools import lru_cache
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E746_'+name+'.json')['bindings'])
check_guard('E746_BOOLEAN_QUALIFICATION')
proofs=proofnodes=unitsteps=decisions=0
def verify_answer(answer,clauses,nvars):
    global proofs,proofnodes,unitsteps,decisions
    localnodes=localunits=localdecisions=0
    def residual(assignment):
        return [(j,[l for l in c if abs(l) not in assignment]) for j,c in enumerate(clauses) if not any(abs(l) in assignment and assignment[abs(l)]==(l>0) for l in c)]
    def walk(node,initial):
        nonlocal localnodes,localunits,localdecisions
        localnodes+=1;assignment=dict(initial)
        for step in node['units']:
            remaining=residual(assignment);assert not any(not ls for _,ls in remaining)
            first=next((j,ls[0]) for j,ls in remaining if len(ls)==1)
            assert first==(step['clause'],step['literal']);lit=step['literal'];assert 0<abs(lit)<=nvars and abs(lit) not in assignment
            assignment[abs(lit)]=lit>0;localunits+=1
        kind=node['kind'];remaining=residual(assignment)
        if kind=='CONFLICT':
            assert node['clause']==next(j for j,ls in remaining if not ls);return 'UNSAT',None
        if kind=='SAT':
            model=node['model'];assert not remaining and len(model)==nvars and all(type(v) is bool for v in model)
            assert all(model[v-1]==a for v,a in assignment.items()) and all(any(model[abs(l)-1]==(l>0) for l in c) for c in clauses);return 'SAT',model
        if kind=='CENSORED':assert node['reason'] in ('TIME_CAP','DECISION_CAP');return 'CENSORED',None
        assert kind=='DECISION' and remaining and all(len(ls)>1 for _,ls in remaining)
        _,shortest=min(remaining,key=lambda x:len(x[1]));v=node['var'];assert v==abs(shortest[0]) and v not in assignment;localdecisions+=1
        status,model=walk(node['positive'],{**assignment,v:True})
        if status!='UNSAT':assert node['negative'] is None;return status,model
        assert node['negative'] is not None;return walk(node['negative'],{**assignment,v:False})
    status,model=walk(answer['proof'],{});assert status==answer['status'] and model==answer['model']
    assert (localnodes,localunits,localdecisions)==(answer['calls'],answer['propagations'],answer['decisions'])
    assert (answer['reason'] is not None)==(status=='CENSORED')
    proofs+=1;proofnodes+=localnodes;unitsteps+=localunits;decisions+=localdecisions
    return status

maps=valid=graphs=clauseschecked=variableschecked=pathswitnessed=0;cases=[]
for label in 'ABCDEFGHI':
    row=readgz('results/E746/v1/'+label+'.jsonl.gz')[0];c=row['case'];alphabet=c['alphabet'];cipher=c['ciphertext'];m=max(cipher)+1;rules=sorted([dict(id='ID',u='',v='',w='')]+c['rules'],key=lambda r:r['id']);words=sorted(c['words'])
    prefixes=sorted({''}|{r['v'] for r in rules if any(w.startswith(r['v']) for w in words)});records=[]
    for p in prefixes:
        for w in words:
            for r in rules:
                n=len(w)-len(p)-len(r['u'])
                if n>=0 and r['v'] in prefixes:
                    mid=w[len(p):len(p)+n]
                    if w==p+mid+r['u']:records.append(dict(incoming_prefix=p,word=w,rule_id=r['id'],emission=mid+r['w'],outgoing_prefix=r['v']))
    assert row['compiler_records']==records;graph=row['graph'];assert graph['complete']
    def local(r,pos):
        s=r['emission'];labels=cipher[pos:pos+len(s)]
        if len(labels)!=len(s):return None
        if any((labels[i]==labels[j])!=(s[i]==s[j]) for i in range(len(s)) for j in range(len(s))):return None
        return sorted([a,alphabet.index(b)] for a,b in dict(zip(labels,s)).items())
    @lru_cache(None)
    def viable(pos,p):
        for r in records:
            if r['incoming_prefix']!=p or local(r,pos) is None:continue
            end=pos+len(r['emission']);q=r['outgoing_prefix']
            if (end==len(cipher) and not q) or viable(end,q):return True
        return False
    expectedback={(pos,p):viable(pos,p) for pos in range(len(cipher)+1) for p in prefixes};assert {(p,q):v for p,q,v in graph['backward_cells']}==expectedback and graph['root_viable']==viable(0,'')
    states=graph['states'];edges=graph['edges'];assert len(states)==len(edges)==len(graph['expanded']) and all(graph['expanded']);ids={tuple(st):j for j,st in enumerate(states)};assert len(ids)==len(states)
    if graph['root_viable']:
        assert states[0]==[0,''];reachable={0};todo=[0]
        while todo:
            node=todo.pop();pos,p=states[node];expected=[]
            for idx,r in enumerate(records):
                if r['incoming_prefix']!=p:continue
                pairs=local(r,pos)
                if pairs is None:continue
                end=pos+len(r['emission']);q=r['outgoing_prefix'];terminal=end==len(cipher) and not q
                if not terminal and not viable(end,q):continue
                to=None if terminal else ids[end,q];expected.append(dict(record=idx,to=to,end=end,assignments=pairs))
                if to is not None and to not in reachable:reachable.add(to);todo.append(to)
            assert sorted(edges[node],key=lambda e:e['record'])==sorted(expected,key=lambda e:e['record'])
        assert reachable==set(range(len(states)))
    else:assert not states and not edges
    assert sum(map(len,edges))==graph['edge_count'];graphs+=1
    enc=row['encoded'];ledger=enc['variables'];x={};nodes={};edgevars={}
    for var,entry in enumerate(ledger,1):
        if entry['kind']=='KEY':x[entry['label'],entry['value']]=var
        elif entry['kind']=='NODE':nodes[entry['node']]=var
        else:assert entry['kind']=='EDGE';node=entry['node'];ordinal=entry['ordinal'];assert entry['record']==edges[node][ordinal]['record'];edgevars[node,ordinal]=var
    assert len(x)==m*len(alphabet) and set(x)=={(j,v) for j in range(m) for v in range(len(alphabet))}
    assert len(nodes)==len(states) and len(edgevars)==sum(map(len,edges)) and len(ledger)==len(x)+len(nodes)+len(edgevars)
    assert enc['key_variables']==[[x[j,v] for v in range(len(alphabet))] for j in range(m)] and enc['node_variables']==[nodes[j] for j in range(len(states))] and enc['edge_variables']==[[edgevars[j,k] for k in range(len(ee))] for j,ee in enumerate(edges)]
    expected=[]
    for j in range(m):
        expected.append([x[j,v] for v in range(len(alphabet))])
        for a,b in combinations(range(len(alphabet)),2):expected.append([-x[j,a],-x[j,b]])
    for v in range(len(alphabet)):
        for a,b in combinations(range(m),2):expected.append([-x[a,v],-x[b,v]])
    for j,ee in enumerate(edges):
        expected.append([-nodes[j]]+[edgevars[j,k] for k in range(len(ee))])
        for k,e in enumerate(ee):
            ev=edgevars[j,k];expected.append([-ev,nodes[j]])
            if e['to'] is not None:expected.append([-ev,nodes[e['to']]])
            for a,b in e['assignments']:expected.append([-ev,x[a,b]])
    expected.append([nodes[0]] if states else [])
    norm=lambda cc:Counter(tuple(sorted(c)) for c in cc)
    assert norm(enc['clauses'])==norm(expected) and all(0<abs(l)<=len(ledger) for cc in enc['clauses'] for l in cc);clauseschecked+=len(expected);variableschecked+=len(ledger)
    # Literal word/rule products, independent of Boolean graph and DPLL.
    def direct(key):
        target=''.join(alphabet[key[j]] for j in cipher);count=0;first=None
        def walk(prefix,emitted,path):
            nonlocal count,first
            assert len(path)<=2*len(target)+2
            for word in words:
                for rule in rules:
                    n=len(word)-len(prefix)-len(rule['u'])
                    if n<0:continue
                    mid=word[len(prefix):len(prefix)+n]
                    if word!=prefix+mid+rule['u']:continue
                    piece=mid+rule['w'];out=emitted+piece
                    if not target.startswith(out):continue
                    newpath=path+[(prefix,word,rule['id'],piece)]
                    if len(out)==len(target) and not rule['v']:
                        count+=1
                        if first is None:first=newpath
                    else:walk(rule['v'],out,newpath)
        walk('','',[]);return count,first
    reference={};allkeys=list(permutations(range(len(alphabet)),m));assert [r['mapping'] for r in row['all_full_map_queries']]==list(map(list,allkeys))
    for q,k in zip(row['all_full_map_queries'],allkeys):
        maps+=1;count,path=direct(k);status=verify_answer(q['answer'],enc['clauses']+[[x[j,v]] for j,v in enumerate(k)],len(ledger));assert status==('SAT' if count else 'UNSAT')
        if count:
            reference[k]=count;valid+=1
            # Construct a satisfying extension of each independent true path.
            manual=[False]*len(ledger)
            for j,v in enumerate(k):manual[x[j,v]-1]=True
            pos=0
            for prefix,word,rid,piece in path:
                node=ids[pos,prefix];record=next(i for i,r in enumerate(records) if (r['incoming_prefix'],r['word'],r['rule_id'],r['emission'])==(prefix,word,rid,piece));ordinal=next(i for i,e in enumerate(edges[node]) if e['record']==record)
                manual[nodes[node]-1]=True;manual[edgevars[node,ordinal]-1]=True;pos+=len(piece)
            assert all(any(manual[abs(l)-1]==(l>0) for l in cc) for cc in enc['clauses']);pathswitnessed+=1
    blocks=[];keys=[];calls=row['enumeration_calls'];assert len(calls)==len(row['accepted'])+1
    for j,answer in enumerate(calls):
        status=verify_answer(answer,enc['clauses']+blocks,len(ledger))
        if j==len(calls)-1:assert status=='UNSAT';break
        assert status=='SAT';model=answer['model'];a=row['accepted'][j];k=a['mapping'];assert tuple(k) in reference and k not in keys
        assert [next(v for v in range(len(alphabet)) if model[x[c,v]-1]) for c in range(m)]==k
        node=0;emitted=''
        for pn,ordinal in a['path']:
            assert pn==node and model[nodes[node]-1] and model[edgevars[node,ordinal]-1];e=edges[node][ordinal];assert all(k[c]==v for c,v in e['assignments']);emitted+=records[e['record']]['emission'];node=e['to']
        assert node is None and emitted==''.join(alphabet[k[c]] for c in cipher);keys.append(k);blocks.append([-x[c,v] for c,v in enumerate(k)])
    assert row['blocking_clauses']==blocks and set(map(tuple,keys))==set(reference) and row['exact_key_count']==len(reference) and row['complete']
    cases.append(dict(id=label,keys=len(reference),variables=len(ledger),clauses=len(enc['clauses']),viable_relaxed_root=graph['root_viable']))
assert maps==35 and valid==12 and len(cases)==9 and cases[-1]['id']=='I' and cases[-1]['viable_relaxed_root'] and cases[-1]['keys']==0
censors=load('results/E746/v1/intentional_censors.json');assert len(censors)==2
for c in censors:assert verify_answer(c['result'],c['clauses'],c['variables'])=='CENSORED' and c['result']['model'] is None and c['result']['reason']==c['name']+'_CAP'
tests=load('results/E746/v1/scientific_tests.json');assert tests['all_complete'] and tests['tests']==16
s=load('results/E746/v1/summary.json');assert (s['cases'],s['accepted_keys'],s['full_map_queries'],s['variables'],s['clauses'])==(9,12,35,variableschecked,clauseschecked)
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS',P2='PASS',cases=cases,scientific_fixtures=16,complete_graphs_checked=graphs,full_injective_assignments_checked=maps,valid_reference_keys=valid,cnf_variables_checked=variableschecked,cnf_clauses_checked=clauseschecked,proofs_checked=proofs,proof_tree_nodes_checked=proofnodes,unit_inferences_checked=unitsteps,decision_nodes_checked=decisions,independent_path_model_extensions=pathswitnessed,intentional_censors_checked=2,producer_helpers_imported=False,source_free_only=True,no_natural_scalability_or_native_claim=True)
p=Path('results/E746/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)

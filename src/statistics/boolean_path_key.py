"""Finite complete DAG and injective common key as explicit Boolean clauses.

Multiple compatible active paths are allowed. A model certifies existence, not
the number of lexical derivations. No corpus, language prior or solver package.
"""
from itertools import combinations
import time

def encode(graph,visible,alphabet_size,target_length):
    if any(type(n) is not int or n<0 for n in (visible,alphabet_size,target_length)):raise ValueError('Nonnegative dimensions')
    if visible>alphabet_size:raise ValueError('Injective alphabet dimension')
    if not graph.get('complete'):raise ValueError('Complete graph required')
    states=graph['states'];edges=graph['edges']
    if len(states)!=len(edges) or len(states)!=len(graph['expanded']) or not all(graph['expanded']):raise ValueError('Complete node lists required')
    if len({tuple(st) for st in states})!=len(states):raise ValueError('Duplicate states')
    if graph['root_viable']:
        if not states or states[0]!=[0,'']:raise ValueError('Root state required')
    elif states or edges:raise ValueError('Nonviable graph must be empty')
    for pos,prefix in states:
        if type(pos) is not int or not 0<=pos<=target_length or not isinstance(prefix,str):raise ValueError('Invalid ranked state')
    variables=[];clauses=[]
    def variable(kind,**fields):variables.append(dict(kind=kind,**fields));return len(variables)
    x=[[variable('KEY',label=c,value=u) for u in range(alphabet_size)] for c in range(visible)]
    for row in x:
        clauses.append(list(row))
        clauses.extend([[-a,-b] for a,b in combinations(row,2)])
    for u in range(alphabet_size):clauses.extend([[-x[a][u],-x[b][u]] for a,b in combinations(range(visible),2)])
    nodes=[variable('NODE',node=j) for j in range(len(states))];edgevars=[]
    for node,ee in enumerate(edges):
        row=[];pos,prefix=states[node]
        for ordinal,e in enumerate(ee):
            end=e['end'];to=e['to'];assign=e['assignments']
            if type(end) is not int or not pos<=end<=target_length:raise ValueError('Invalid edge end')
            if to is None:
                if end!=target_length:raise ValueError('Premature terminal')
            else:
                if type(to) is not int or not 0<=to<len(states) or states[to][0]!=end or (end,int(not states[to][1]))<=(pos,int(not prefix)):raise ValueError('Non-increasing edge rank')
            if any(len(pair)!=2 or any(type(v) is not int for v in pair) or not 0<=pair[0]<visible or not 0<=pair[1]<alphabet_size for pair in assign):raise ValueError('Invalid assignment')
            if len({p[0] for p in assign})!=len(assign) or len({p[1] for p in assign})!=len(assign):raise ValueError('Locally injective pairs required')
            ev=variable('EDGE',node=node,ordinal=ordinal,record=e['record']);row.append(ev)
            clauses.append([-ev,nodes[node]])
            if to is not None:clauses.append([-ev,nodes[to]])
            clauses.extend([[-ev,x[c][u]] for c,u in assign])
        edgevars.append(row)
        clauses.append([-nodes[node]]+row)
    clauses.append([nodes[0]] if graph['root_viable'] else [])
    return dict(variables=variables,clauses=clauses,key_variables=x,node_variables=nodes,edge_variables=edgevars,scope='FINITE_GRAPH_KEY_EXISTENCE_NOT_PATH_COUNT')

def check_model(clauses,model):
    if any(type(v) is not bool for v in model):return False
    return all(any(0<abs(lit)<=len(model) and model[abs(lit)-1]==(lit>0) for lit in clause) for clause in clauses)

def solve(clauses,variables,max_decisions=10000,seconds_cap=30):
    if type(variables) is not int or variables<0 or type(max_decisions) is not int or max_decisions<0 or seconds_cap<0:raise ValueError('Invalid caps')
    if any(type(l) is not int or l==0 or abs(l)>variables for c in clauses for l in c):raise ValueError('Invalid literal')
    start=time.perf_counter();deadline=start+seconds_cap;decisions=propagations=calls=0;reason=None
    def visit(initial):
        nonlocal decisions,propagations,calls,reason
        calls+=1;assigned=dict(initial);steps=[]
        while True:
            if time.perf_counter()>=deadline:reason='TIME_CAP';return dict(kind='CENSORED',units=steps,reason=reason),None
            residual=[];unit=None
            for ci,clause in enumerate(clauses):
                if any(abs(l) in assigned and assigned[abs(l)]==(l>0) for l in clause):continue
                unknown=[l for l in clause if abs(l) not in assigned]
                if not unknown:return dict(kind='CONFLICT',units=steps,clause=ci),None
                residual.append((ci,unknown))
                if len(unknown)==1 and unit is None:unit=(ci,unknown[0])
            if unit is None:break
            ci,lit=unit;assigned[abs(lit)]=lit>0;steps.append(dict(literal=lit,clause=ci));propagations+=1
        if not residual:
            model=[assigned.get(v,False) for v in range(1,variables+1)];assert check_model(clauses,model)
            return dict(kind='SAT',units=steps,model=model),model
        if decisions>=max_decisions:reason='DECISION_CAP';return dict(kind='CENSORED',units=steps,reason=reason),None
        _,shortest=min(residual,key=lambda item:len(item[1]));var=abs(shortest[0]);decisions+=1
        positive,model=visit({**assigned,var:True});node=dict(kind='DECISION',units=steps,var=var,positive=positive,negative=None)
        if model is not None or reason is not None:return node,model
        negative,model=visit({**assigned,var:False});node['negative']=negative;return node,model
    proof,model=visit({});status='SAT' if model is not None else 'CENSORED' if reason is not None else 'UNSAT'
    return dict(status=status,reason=reason,model=model,proof=proof,decisions=decisions,propagations=propagations,calls=calls,seconds=time.perf_counter()-start,unsat_requires_checked_proof=True)

def extract_key_path(encoded,model,graph):
    if not check_model(encoded['clauses'],model):raise ValueError('Invalid Boolean model')
    key=[]
    for row in encoded['key_variables']:
        choices=[u for u,var in enumerate(row) if model[var-1]]
        if len(choices)!=1:raise ValueError('Non-unique label assignment')
        key.append(choices[0])
    if len(key)!=len(set(key)):raise ValueError('Noninjective model')
    node=0;path=[]
    while True:
        choices=[j for j,var in enumerate(encoded['edge_variables'][node]) if model[var-1]]
        if not choices:raise ValueError('No active continuation')
        ordinal=choices[0];e=graph['edges'][node][ordinal];path.append([node,ordinal])
        if e['to'] is None:break
        node=e['to']
        if len(path)>len(graph['states'])+1:raise ValueError('Nonterminating path')
    return key,path

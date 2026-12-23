"""Finite parallel-disjoint lexical relation, not a Sanskrit grammar.

Integer units are supplied. Exact counts distinguish labelled derivations;
witness caps and graph exhaustion are separate. No learned scores or cascade.
"""
from dataclasses import dataclass
from collections import deque

@dataclass(frozen=True)
class Rule:
    id:str
    kind:str
    x:tuple=()
    u:tuple=()
    v:tuple=()
    w:tuple=()

OPTION=Rule('OPTION','OPTION')

class System:
    def __init__(self,alphabet,words,rules=()):
        self.alphabet=tuple(alphabet);self.words=tuple(tuple(z) for z in words);self.rules=(OPTION,)+tuple(rules)
        if not self.alphabet or len(set(self.alphabet))!=len(self.alphabet) or any(type(a) is not int for a in self.alphabet):raise ValueError('Invalid integer alphabet')
        if not self.words or any(not z for z in self.words) or len(set(self.words))!=len(self.words):raise ValueError('Empty or duplicate lexical word')
        if len({r.id for r in self.rules})!=len(self.rules) or any(not isinstance(r.id,str) or not r.id for r in self.rules):raise ValueError('Duplicate or missing rule ID')
        for r in self.rules[1:]:
            if any(type(s) is not tuple for s in (r.x,r.u,r.v,r.w)):raise ValueError('Rule words must be tuples')
            if r.kind not in ('JOIN','FINAL') or not r.u:raise ValueError('Invalid nonoptional rule')
            if r.kind=='JOIN' and (not r.v or not r.w):raise ValueError('Cancelling or empty-prefix JOIN')
            if r.kind=='FINAL' and r.v:raise ValueError('Nonempty terminal prefix')
        if any(type(a) is not int or a not in self.alphabet for z in self.words for a in z):raise ValueError('Unknown lexical unit')
        if any(type(a) is not int or a not in self.alphabet for r in self.rules for z in (r.x,r.u,r.v,r.w) for a in z):raise ValueError('Unknown rule unit')

    def weak_overlaps(self):
        bad=[]
        for i,z in enumerate(self.words):
            for outgoing in self.rules:
                if not outgoing.x:continue
                suffix=outgoing.x+outgoing.u
                if z[-len(suffix):]!=suffix:continue
                start=len(z)-len(suffix)
                for incoming in self.rules:
                    if incoming.kind=='JOIN' and z[:len(incoming.v)]==incoming.v and start<len(incoming.v)<=start+len(outgoing.x):
                        bad.append(dict(word=i,incoming=incoming.id,outgoing=outgoing.id))
        return bad

    def to_dict(self):
        return dict(alphabet=list(self.alphabet),words=[list(z) for z in self.words],rules=[dict(id=r.id,kind=r.kind,x=list(r.x),u=list(r.u),v=list(r.v),w=list(r.w)) for r in self.rules[1:]])

def from_dict(d):return System(d['alphabet'],d['words'],[Rule(r['id'],r['kind'],*(tuple(r[k]) for k in ('x','u','v','w'))) for r in d['rules']])

def emission(word,incoming,rule):
    suffix=rule.x+rule.u
    if len(word)<len(incoming)+len(suffix) or word[:len(incoming)]!=incoming:return None
    if suffix and word[-len(suffix):]!=suffix:return None
    end=len(word)-len(rule.u) if rule.u else len(word)
    return word[len(incoming):end]+rule.w

def apply_analysis(system,word_indices,rule_ids):
    if not word_indices or len(word_indices)!=len(rule_ids):raise ValueError('Nonempty equally sized analysis required')
    lookup={r.id:r for r in system.rules};incoming=();out=();emissions=[]
    for j,(i,rid) in enumerate(zip(word_indices,rule_ids)):
        if type(i) is not int or not 0<=i<len(system.words) or rid not in lookup:raise ValueError('Unknown analysis item')
        r=lookup[rid];last=j==len(word_indices)-1
        if (last and r.kind=='JOIN') or (not last and r.kind=='FINAL'):raise ValueError('Rule position mismatch')
        e=emission(system.words[i],incoming,r)
        if e is None:raise ValueError('Overlapping or mismatched decomposition')
        emissions.append(e);out+=e;incoming=r.v
    assert not incoming
    return out,tuple(emissions)

def forward(system,word_indices,max_analyses=100000):
    if not word_indices or max_analyses<0:raise ValueError('Invalid finite forward query')
    if any(type(i) is not int or not 0<=i<len(system.words) for i in word_indices):raise ValueError('Unknown lexical index')
    stack=[(0,(),(),(),())];rows=[]
    while stack:
        j,incoming,out,ids,emits=stack.pop()
        for r in reversed(system.rules):
            if (j==len(word_indices)-1 and r.kind=='JOIN') or (j<len(word_indices)-1 and r.kind=='FINAL'):continue
            e=emission(system.words[word_indices[j]],incoming,r)
            if e is None:continue
            if j==len(word_indices)-1:
                if len(rows)>=max_analyses:return dict(status='CENSORED_FORWARD',count=None,analyses=rows)
                rows.append(dict(words=list(word_indices),rules=list(ids+(r.id,)),output=list(out+e),emissions=[list(v) for v in emits+(e,)]))
            else:stack.append((j+1,r.v,out+e,ids+(r.id,),emits+(e,)))
    return dict(status='EXACT',count=str(len(rows)),analyses=rows)

def inverse(system,surface,witness_cap=16,max_states=10000,max_edges=100000):
    surface=tuple(surface)
    if any(type(a) is not int or a not in system.alphabet for a in surface):raise ValueError('Unknown surface unit')
    if any(type(c) is not int or c<0 for c in (witness_cap,max_states,max_edges)):raise ValueError('Invalid resource cap')
    overlaps=system.weak_overlaps()
    if overlaps:raise ValueError('Weak context overlap: '+repr(overlaps))
    def censored(reason):return dict(status='CENSORED_GRAPH',reason=reason,count=None,witnesses=[],states=len(graph),edges=edge_count,witnesses_truncated=None)
    start=(0,());graph={};edge_count=0
    if max_states==0:return censored('STATE_CAP')
    graph[start]=[];queue=deque([start])
    while queue:
        state=queue.popleft();pos,incoming=state
        for i,z in enumerate(system.words):
            for r in system.rules:
                e=emission(z,incoming,r)
                if e is None or surface[pos:pos+len(e)]!=e:continue
                if r.kind in ('OPTION','FINAL') and pos+len(e)==len(surface):
                    if edge_count>=max_edges:return censored('EDGE_CAP')
                    graph[state].append((i,r.id,e,None));edge_count+=1
                if r.kind in ('OPTION','JOIN'):
                    nxt=(pos+len(e),r.v)
                    assert (nxt[0],0 if nxt[1] else 1)>(pos,0 if incoming else 1),'Non-increasing state rank'
                    if nxt not in graph:
                        if len(graph)>=max_states:return censored('STATE_CAP')
                        graph[nxt]=[];queue.append(nxt)
                    if edge_count>=max_edges:return censored('EDGE_CAP')
                    graph[state].append((i,r.id,e,nxt));edge_count+=1
    counts={}
    for state in sorted(graph,key=lambda s:(s[0],0 if s[1] else 1),reverse=True):
        counts[state]=sum(1 if nxt is None else counts[nxt] for _,_,_,nxt in graph[state])
    witnesses=[];stack=[(start,(),(),())]
    while stack and len(witnesses)<witness_cap:
        state,words,rules,emits=stack.pop()
        for i,rid,e,nxt in reversed(graph[state]):
            if nxt is None:
                if len(witnesses)<witness_cap:witnesses.append(dict(words=list(words+(i,)),rules=list(rules+(rid,)),emissions=[list(v) for v in emits+(e,)]))
            elif counts[nxt]:stack.append((nxt,words+(i,),rules+(rid,),emits+(e,)))
    return dict(status='EXACT',count=str(counts[start]),witnesses=witnesses,states=len(graph),edges=edge_count,witnesses_truncated=counts[start]>len(witnesses),count_unit='LABELLED_LEXICAL_ANALYSES',rank_checked=True)

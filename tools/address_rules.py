"""Address-only administrative conventions on complete invented ledgers."""
from itertools import permutations,product,groupby
from collections import Counter
from dataclasses import dataclass

@dataclass(frozen=True)
class Item:
    number:int
    kind:str
    order:int
    block:int
    line:int

DATA={'P0','P1','L0','Pc'}
AUX={'header','tail','object','continued'}
RULES=('id','all','prose','physical','paragraph','panels','unknown')

def accept(ledger):
    if set(ledger)!={'group','items'} or ledger['group']!='mock' or type(ledger['items'])!=list:raise ValueError
    for r in ledger['items']:
        if type(r)!=Item or set(vars(r))!={'number','kind','order','block','line'}:raise ValueError
        if r.kind not in DATA|AUX or any(type(v)!=int or v<=0 for v in (r.order,r.line,r.number,r.block)):raise ValueError
    return [i for i,r in enumerate(ledger['items']) if r.kind in DATA]

# None: unknown. Empty set: a known failure. Distinct composite identities are alternatives.
def possible(ledger,k,rule,prior=None):
    ids=accept(ledger)
    v=ledger['items']
    if rule=='unknown':return None
    if rule=='panels':
        if prior is None:return None
        k-=prior
    if rule=='id':return {(i,) for i in ids if v[i].number==k}
    if rule in ('prose','paragraph'):ids=[i for i in ids if v[i].kind in ('P0','P1')]
    units={}
    for i in ids:
        units.setdefault(v[i].line if rule=='physical' else i,[]).append(i)
    out=set()
    for u in units.values():
        lhs=[min(v[i].order for i in a) for a in units.values() if rule!='paragraph' or v[a[0]].block==v[u[0]].block]
        o=min(v[i].order for i in u)
        if sum(t<o for t in lhs)<k<=sum(t<=o for t in lhs):out.add(tuple(sorted(u)))
    return out

def brute(ledger,k,rule,prior=None):
    accept(ledger)
    if rule=='unknown' or (rule=='panels' and prior is None):return None
    t=ledger['items']
    keep=[i for i,v in enumerate(t) if v.kind not in AUX]
    if rule=='id':return {(i,) for i,r in enumerate(t) if r.kind not in AUX and r.number==k}
    answers=set()
    for order in permutations(keep):
        if any(t[i].order>t[j].order for i,j in zip(order,order[1:])):continue
        groups={}
        for i in order:
            if rule=='physical':
                groups.setdefault(t[i].line,[]).append(i)
            elif rule in ('paragraph','prose') and t[i].kind not in ('P0','P1'):continue
            else:groups[i]=[i]
        counter=Counter()
        for g in groups.values():
            b=t[g[0]].block if rule=='paragraph' else 0
            counter[b]+=1
            if counter[b]+(prior if rule=='panels' else 0)==k:answers.add(tuple(sorted(g)))
    return answers

def test():
    count=0
    def form(v):return dict(group='mock',items=v)
    alphabet=[Item(1,'P0',1,1,1),Item(1,'L0',1,1,2),Item(3,'P1',2,1,1),
              Item(4,'Pc',3,1,3),Item(5,'P0',3,2,4),Item(1,'continued',2,2,4)]
    for n in range(5):
        for seq in product(alphabet,repeat=n):
            x=form(list(seq))
            for k in range(1,6):
                for r in RULES:
                    assert possible(x,k,r,1)==brute(x,k,r,1)
                    count+=1
    x=form(alphabet[:])
    assert possible(x,2,'id')==set() and possible(x,3,'id')=={(2,)}
    assert len(possible(x,1,'id'))==2 and len(possible(x,1,'paragraph'))==2
    assert possible(x,1,'all')=={(0,),(1,)} and possible(x,1,'physical')=={(0,2),(1,)}
    assert possible(x,2,'panels') is None
    for k in ('header','object','tail','continued'):
        x['items'].append(Item(3,k,1,1,1))
        assert possible(x,3,'id')=={(2,)} and possible(x,1,'all')=={(0,),(1,)}
    x['items'].append(Item(2,'P0',1,1,1))
    assert possible(x,3,'id')=={(2,)} and possible(x,3,'all')!={(2,)}
    for bad in (dict(x,group='outside'),dict(x,text='canary'),form([dict(number=1,word='canary')])):
        try:accept(bad)
        except ValueError:pass
        else:raise AssertionError
    print(count,'invented reference checks')
if __name__=='__main__':test()

"""Practice only. The solver sees one or two encrypted clues and spelling sets.
Neither corpus order nor the third encrypted name is a solver argument.
"""
import json, sys, time, threading, os, unicodedata, re
from hashlib import sha256
from itertools import permutations,product
from collections import Counter,defaultdict
from pathlib import Path
from math import factorial

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT/'tmp/anonymous_third_practice_20261216'
INVENTORY = ROOT/'results/preparation/brumbaugh_numeral_control.json'
PIN='83639c8a7fb2a7e21f12b938cdfa93ec5e73a26975ec8a1107226102a3a2e97c'
OUTPUT = ROOT/'results/preparation/anonymous_third_practice.json'
ARMS=('two','first','second','oracle','missing')
GROUPS=('M','P.20','P.27')
ALPHA='abcdefghijklmnopqrstuvwxyz'


def sha(b):return sha256(b).hexdigest()


def dump(d):
    return (json.dumps(d,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()


def normalize(word):
    s=''.join(c for c in unicodedata.normalize('NFD',word.lower())
              if not unicodedata.combining(c) and c!=' ')
    assert re.fullmatch('[a-z]+',s)
    return s


def private(label, value):
    with (PRIVATE/label).open('xb') as f:f.write(value)


def seal(name, obj, previous=''):
    b=dump(obj)
    assert len(b)<12*2**20
    private(name+'.json',b)
    checked=(PRIVATE/(name+'.json')).read_bytes()
    assert b==checked
    summary=dict(bytes=len(b),digest=sha(b),items=len(obj),parent=previous,
                 program=sha(Path(__file__).read_bytes()),source=PIN,cpu=time.process_time())
    private(name+'.seal',dump(summary))
    print(summary)


def read(name, parent=''):
    s=(PRIVATE/(name+'.seal')).read_bytes()
    m=json.loads(s)
    b=(PRIVATE/(name+'.json')).read_bytes()
    assert (m['program'],m['source'],m['parent'])==(sha(Path(__file__).read_bytes()),PIN,parent)
    assert (m['digest'],m['bytes'])==(sha(b),len(b))
    d=json.loads(b)
    assert len(d)==m['items']
    return d,sha(s)


def allocation():
    raw=INVENTORY.read_bytes()
    assert sha(raw)==PIN
    # Only these two fields enter practice. No earlier chart, index or scores.
    d=json.loads(raw)
    records=d['inventory']
    exclude=set(map(tuple,d['exposed']))
    assert len(records)==369 and len(exclude)==8 and exclude<=set(map(tuple,records))
    entries={};pool=Counter()
    for rid,spelling in records:
        name=normalize(spelling)
        pool[name]+=1
        group,k=rid.rsplit('.',1)
        assert group in GROUPS and k.isnumeric()
        if (rid,spelling) not in exclude:
            entries.setdefault((group,int(k)),name)
    assert len(entries)==275
    groups={};triples=[]
    for g in GROUPS:
        ids=sorted(k for h,k in entries if h==g)
        groups[g]=dict(entries=len(ids),unused=len(ids)%3)
        for i in range(0,len(ids)-2,3):
            # Index objects are internal only. The suffix name is not supplied at fit.
            triple=tuple((g,j) for j in ids[i:i+3])
            triples.append(triple)
    assert len(set(i for t in triples for i in t))==3*len(triples)
    return entries,pool,groups,triples


def stream(label,*v):
    return sha(dump(['third-name-20261216-v1',label,*v]))


def perm(i):
    return sorted(range(26),key=lambda h:stream('handle',i,h))


def encrypted(name,i):
    table=dict(zip(ALPHA,perm(i),strict=True))
    return [table[c] for c in name]


def clue_case(i,a,b,pool):
    x=encrypted(a,i);y=encrypted(b,i)
    vocab=sorted(pool)
    missing=[s for s in vocab if s!=b]
    assert b not in missing and b in vocab and a in vocab
    return [([x,y],[vocab,vocab]),([x],[vocab]),([y],[vocab]),([x,y],[[a],[b]]),
            ([x,y],[missing,missing])]


def prepare():
    data,pool,_,triples=allocation()
    records={}
    for i,(a,b,_) in enumerate(triples):
        for arm,example in zip(ARMS,clue_case(i,data[a],data[b],pool),strict=True):
            records[stream('case',i,arm)]=example
    assert len(records)==len(triples)*5
    seal('offers',records)


def extend(d,x,s):
    if len(s)!=len(x):return None
    m=d.copy()
    for k,c in zip(x,s):
        if k in m:
            if m[k]!=c:return None
        elif c in m.values():return None
        else:m[k]=c
    return m


def solve(clues,dictionaries,alphabet=ALPHA):
    n=len(alphabet)
    assert len(clues)==len(dictionaries) and 1<=len(clues)<=2
    seen=set(h for r in clues for h in r)
    assert seen<=set(range(n))
    # Each admissible tuple of distinct spellings BY POSITION yields exactly
    # one partial injection. The two choices may be the same spelling.
    maps=[{}]
    for seq,lex in zip(clues,dictionaries):
        assert len(lex)==len(set(lex))
        maps=[m for d in maps for s in lex if (m:=extend(d,seq,s)) is not None]
    guess=[None]*n
    if maps:
        free=set(range(n))-seen
        for m in maps:
            assert set(m)==seen
            if len(free)==1:
                left,=set(alphabet)-set(m.values())
                m[next(iter(free))]=left
        for h in range(n):
            unique={d.get(h) for d in maps}
            if len(unique)==1:guess[h]=unique.pop()
    # At least two unused letters can always be exchanged on unused handles.
    return dict(table=guess,partial=len(maps),full=len(maps)*factorial(n-len(seen)))


def fit():
    offers,parent=read('offers')
    calls={k:solve(*pair) for k,pair in offers.items()}
    seal('calls',calls,parent)


def exhaustive(clues,lists,alphabet):
    good=[p for p in permutations(alphabet)
          if all(''.join(p[i] for i in x) in lex for x,lex in zip(clues,lists))]
    table=[]
    for i in range(len(alphabet)):
        col={p[i] for p in good}
        table.append(col.pop() if len(col)==1 else None)
    return len(good),table


def tests():
    assert normalize('JÍ Vü')=='jivu'
    n=0
    for alpha in ('ab','abc','abcd'):
        k=len(alpha)
        names=[''.join(w) for w in product(alpha,repeat=2)]
        vocab=[names, names[:k+1],names[1::2],[names[-1]],[]]
        ren=tuple(reversed(range(k)))
        for a,b in product(product(range(k),repeat=2),repeat=2):
            for lex in vocab:
                clues=[a,b]
                base=solve(clues,[lex]*2,alpha)
                assert (base['full'],base['table'])==exhaustive(clues,[lex]*2,alpha)
                other=solve([[ren[h] for h in r] for r in clues],[lex[::-1]]*2,alpha)
                assert base['full']==other['full'] and [other['table'][h] for h in ren]==base['table']
                n+=1
    assert solve([[1,0]],[['ab']],'abc')['table']==['b','a','c']
    assert solve([[1,1]],[['ab']],'abc')['table']==[None]*3
    assert solve([[1,1],[1,1]],[['aa'],['aa']],'abc')['table']==[None,'a',None]
    assert solve([[0],[1]],[['a'],['a']],'abc')['full']==0
    assert solve([[0],[1]],[['a','b'],['b','c']],'abc')['table']==[None]*3
    assert grade_letters('abba',[0,1,1,0],['a',None])==[2,0,2,1,0,1]
    assert grade_letters('abba',[0,1,1,0],[None,'a'])==[0,2,2,0,1,1]
    print('passed',n,'tiny clue, completion and relabeling checks')


def grade_letters(name,x,table):
    # No dictionary argument. Outputs correct / wrong / abstained for all
    # positions, then for unique handles within this third.
    flags=[2 if table[h] is None else int(table[h]!=c) for c,h in zip(name,x,strict=True)]
    types=dict(zip(x,flags))
    assert all(types[h]==v for h,v in zip(x,flags))
    return [v.count(j) for v in (flags,list(types.values())) for j in range(3)]


def addrows(rows):
    totals={}
    for arm in ARMS:
        values=[r['scores'][arm] for r in rows]
        bytype=defaultdict(list)
        for r,v in zip(rows,values):bytype[r['name']].append(v)
        result=dict(letters=[sum(v[i] for v in values) for i in range(3)],
                    handles=[sum(v[i] for v in values) for i in range(3,6)],
                    types=len(bytype),complete=sum(v[1]==v[2]==0 for v in values),
                    any_wrong=sum(v[1]>0 for v in values),silent=sum(v[0]+v[1]==0 for v in values),
                    fully_called=sum(v[2]==0 for v in values),
                    empty=sum(r['empty'][arm] for r in rows),
                    exact_all_repetitions=sum(all(z[1]==z[2]==0 for z in v) for v in bytype.values()),
                    error_any_repetition=sum(any(z[1] for z in v) for v in bytype.values()),
                    silent_all_repetitions=sum(all(z[1]+z[0]==0 for z in v) for v in bytype.values()))
        assert sum(result['letters'])==sum(len(r['name']) for r in rows)
        assert sum(result['handles'])==sum(len(set(r['name'])) for r in rows)
        totals[arm]=result
    better=max(totals[a]['letters'][0] for a in ('first','second'))
    gains=[r['scores']['two'][0]-max(r['scores'][a][0] for a in ('first','second')) for r in rows]
    assert all(v>=0 for v in gains)
    return dict(targets=len(rows),scores=totals,better_single=better,
                gain=totals['two']['letters'][0]-better,paired_gain=sum(gains),paired_improve=sum(g>0 for g in gains),
                identical_clues=sum(r['identical'] for r in rows),last_unused=sum(r['last'] for r in rows),
                shared=sum(r['shared'] for r in rows),in_dictionary=sum(r['in_pool'] for r in rows),
                in_reduced_dictionary=sum(r['in_reduced'] for r in rows))


def grade():
    prior=sha((PRIVATE/'offers.seal').read_bytes())
    predictions,locked=read('calls',prior)
    entries,pool,groups,triples=allocation()
    assert len(predictions)==len(triples)*len(ARMS)
    # The only target operation before comparison is table substitution.
    targets=[entries[c] for _,_,c in triples]
    freq=Counter(targets)
    occurrences=Counter(entries[x] for tri in triples for x in tri)
    rows=[]
    for i,(k1,k2,k3) in enumerate(triples):
        x=encrypted(entries[k3],i)
        calls={a:predictions[stream('case',i,a)] for a in ARMS}
        out={a:[p['table'][h] for h in x] for a,p in calls.items()}
        a,b,c=entries[k1],entries[k2],entries[k3]
        points={arm:grade_letters(c,x,r['table']) for arm,r in calls.items()}
        for arm,y in out.items():
            assert points[arm][:3]==[sum(p==q for p,q in zip(y,c)),
                                     sum(p is not None and p!=q for p,q in zip(y,c)),y.count(None)]
        for arm,known in [('first',a),('second',b),('two',a+b),('oracle',a+b)]:
            possible=sum(letter in known or len(set(known))==25 for letter in c)
            assert points[arm][1]==0 and points[arm][0]<=possible and calls[arm]['full']>=1
            if arm=='oracle':assert points[arm][0]==possible
        for arm in ('first','second'):
            assert all(z is None or z==w for z,w in zip(out[arm],out['two']))
        known=set(a+b)
        assert all((not r['full'])== (r['partial']==0) for r in calls.values())
        assert c in pool
        rows.append(dict(group=k1[0],name=c,len=len(c),scores=points,empty={j:v['full']==0 for j,v in calls.items()},
                         identical=a==b,in_pool=c in pool,in_reduced=c!=b,
                         within=c in (a,b),repeated=freq[c]>1,repeat_any=occurrences[c]>1,
                         ambiguous_entry=pool[c]>1,shared=sum(q in known for q in c),
                         last=sum(q not in known for q in c) if len(known)==25 else 0))
    assert sha((PRIVATE/'calls.seal').read_bytes())==locked
    summary={}
    for tag in (*GROUPS,'P','both'):
        sample=[r for r in rows if tag=='both' or r['group'].startswith(tag)]
        entry=summary[tag]=dict(total=addrows(sample))
        for name in ('len','within','repeated','repeat_any','ambiguous_entry','in_reduced'):
            entry[name]={str(k):addrows([r for r in sample if r[name]==k]) for k in sorted({r[name] for r in sample})}
    bycase=[{k:v for k,v in r.items() if k!='name'} for r in rows]
    # Sort by a digest of the aggregate vector only. Do not release addresses.
    bycase.sort(key=lambda r:sha(dump(r)))
    rule=all(summary[w]['total']['gain']>0 for w in ('M','P')) and summary['both']['total']['scores']['missing']['letters'][1]==0
    result=dict(arms=ARMS,inventory=len(pool),selected_types=len(set(entries.values())),
                triples=groups,summary=summary,cases=bycase,advance=rule,
                program=sha(Path(__file__).read_bytes()),input_sha256=PIN,commitment=locked,
                cpu=time.process_time())
    raw=dump(result)
    assert len(raw)<2**20
    with OUTPUT.open('xb') as f:f.write(raw)
    private('graded.seal',dump(dict(sha256=sha(raw),cpu=time.process_time())))
    print('completed',len(rows),'triples',len(raw),'aggregate bytes',sha(raw),'cpu',time.process_time())


def monitor():
    while True:
        if time.process_time()>=50 or time.monotonic()-T0>=90:os._exit(76)
        time.sleep(.05)


if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__ and Path.cwd()==ROOT
    T0=time.monotonic()
    threading.Thread(target=monitor,daemon=True).start()
    action,=sys.argv[1:]
    if action=='tests':tests()
    else:
        assert action in ('prepare','fit','grade')
        if action=='prepare':PRIVATE.mkdir()
        private(action+'.began',b'one practice pass\n')
        {'prepare':prepare,'fit':fit,'grade':grade}[action]()

"""External exposedTRAIN only. Form-only scoring in predecessor_exchange, separate grade join."""
from collections import Counter,defaultdict,namedtuple
from fractions import Fraction
from pathlib import Path
from random import Random
from hashlib import sha256
from os.path import commonprefix
import json,sys,time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(1,str(ROOT/'src/statistics'))
import lemma_control as L
from predecessor_exchange import Model,end,seed,NAMES

SOURCES={
    'Latin':('20261123_ittb',41136848,'219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e',22775,334407),
    'Gothic':('20261123_gothic_dictionary',3310717,'328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639',3387,34983)
}
Occ=namedtuple('Occ','sid index final prev word lemma num case')
CAP=64
ROWS=8


def noun(t):
    _,_,lemma,pos,features=t
    def one(k):
        values=[f[len(k):] for f in features if f.startswith(k)]
        return values[0] if len(values)==1 and values[0].isalpha() else ''
    n,c=one('Number='),one('Case=')
    return (lemma,n,c) if pos=='NOUN' and n and c else ('','','')


def project(raw,guard):
    blocks=[]
    seen=nt=0
    for sid,(_,rows) in enumerate(L.sentences(raw)):
        if sid%100==0:
            blocks.append([])
            guard()
        toks,_=L.eligible(rows)
        nt+=len(toks)
        seen+=1
        # Surface path uses no tags. Confirm entirely from spelling + indexing.
        gaps=set()
        idx={}
        for ln,r in rows:
            if '-' in r[0]:
                lo,hi=map(int,r[0].split('-'))
                gaps.update(range(lo,hi+1))
            elif '.' not in r[0]:
                assert int(r[0]) not in idx
                idx[int(r[0])]=(ln,r[1])
        plain=[(i,w) for i,(ln,w) in idx.items() if i not in gaps and w.isalpha()]
        assert [(t[0],t[1]) for t in toks]==plain
        for j in range(2,len(toks)):
            a,b=toks[j-1:j+1]
            if b[0]!=a[0]+1 or idx[b[0]][0]!=idx[a[0]][0]+1:continue
            blocks[-1].append(Occ(sid,b[0],j==len(toks)-1,a[1],b[1],*noun(b)))
    return blocks,seen,nt


def annotated(x,y):
    return bool(x.lemma and x.lemma==y.lemma and x.num==y.num and x.case!=y.case)


def options(rows,gram):
    by=defaultdict(list)
    for r in rows:
        if len(r.word)>=2 and (not gram or r.lemma):
            by[r.word].append(r)
    prefix=defaultdict(list)
    pairs=[]
    for w in sorted(by,key=lambda w:(len(w),w)):
        n=max(2,len(w)-3)
        for z in prefix[w[:n]]:
            pairs.append((z,w))
        assert len(pairs)<=300000
        for j in range(n,len(w)+1):
            prefix[w[:j]].append(w)
    return by,pairs


def choose(group,pair,gram,salt,limit=ROWS):
    a,b=pair
    # Exact qualifying Cartesian size and uniform rank sample without making the full product.
    A,B=([r for r in group[w] if r.prev not in pair] for w in pair)
    if not A or not B:return 0,[]
    def cells(r):
        return ((r.lemma,r.num,''),(r.lemma,r.num,r.case)) if gram else ((),)
    counts=Counter()
    for r in B:
        for g in cells(r):
            for key in ((None,None),(r.sid,None),(None,r.prev),(r.sid,r.prev)):counts[g,key]+=1
    runs=[]
    total=0
    for r in A:
        n=0
        for i,g in enumerate(cells(r)):
            m=counts[g,(None,None)]-counts[g,(r.sid,None)]-counts[g,(None,r.prev)]+counts[g,(r.sid,r.prev)]
            n+=(-1 if i else 1)*m
        assert n>=0
        if n:runs.append((total,total+n,r))
        total+=n
    ranks=sorted(Random(seed('sample',salt,a,b)).sample(range(total),min(total,limit)),reverse=True)
    result=[]
    for lo,hi,x in runs:
        if not ranks:break
        if ranks[-1]>=hi:continue
        candidates=[y for y in B if x.sid!=y.sid and x.prev!=y.prev and (not gram or annotated(x,y))]
        assert len(candidates)==hi-lo
        while ranks and ranks[-1]<hi:
            result.append((x,candidates[ranks.pop()-lo]))
    assert not ranks and len(set(result))==min(total,limit)
    return total,result


def offers(rows,gram,salt,guard):
    group,pairs=options(rows,gram)
    pairs.sort(key=lambda p:(seed('pairs',salt,*p),p))
    blind=[]
    truth=[]
    possible=tried=0
    for a,b in pairs:
        guard()
        tried+=1
        n,reps=choose(group,(a,b),gram,salt)
        if not n:continue
        possible+=n
        pair=(a,b) if seed('alternatives',salt,a,b)%2 else (b,a)
        slots=[]
        answers=[]
        for x,y in reps:
            if seed('slots',salt,a,b,x.sid,x.index,y.sid,y.index)%2:x,y=y,x
            slots.append((x.prev,y.prev))
            answers.append((x,y))
        blind.append((pair,slots))
        truth.append(answers)
        if len(blind)==CAP:break
    return blind,truth,dict(candidate_pairs=len(pairs),checked=tried,unexamined=len(pairs)-tried,
                            retained_pairs=len(blind),occurrences_in_retained_pairs=possible)


def average(v):
    return str(sum(v,Fraction(0))/len(v)) if v else None


def ledger(rows):
    out={}
    weights=defaultdict(list)
    for pair,flags,score in rows:
        weights[pair].append(score)
    for i,name in enumerate(NAMES):
        win=sum(s[i]==1 for _,_,s in rows)
        lose=sum(s[i]==-1 for _,_,s in rows)
        out[name]=dict(wlt=[win,lose,len(rows)-win-lose],
                       mean=average([Fraction(sum(s[i]+1 for s in batch),2*len(batch)) for batch in weights.values()]),
                       decided=average([Fraction(sum(s[i]==1 for s in batch),sum(s[i]!=0 for s in batch))
                                         for batch in weights.values() if any(s[i] for s in batch)]))
    return dict(comparisons=len(rows),pairs=len(weights),methods=out)


def results(rows):
    names=['equal_predecessor_ends','whole_diff_last2','target_ends_equal',
        'zero_seen','one_seen','both_seen','annotated','same_lemma','familiar_lemma','familiar_prefix',
        'target_length_diff','same_final_role','same_index','seen_both_targets_before','echo_tied']
    return {'all':ledger(rows),**{k:ledger([r for r in rows if k in r[1]]) for k in names}}


def join(batch,pred,train):
    out=[]
    slots_used=Counter()
    forms=Counter()
    q=set()
    labels=defaultdict(set)
    words=Counter()
    predecessors=set()
    for r in train:
        words[r.word]+=1
        words[r.prev]+=1
        if r.lemma:labels[r.lemma].add((r.prev,r.word))
    other=Counter()
    for w in words:
        for j in range(max(2,len(w)-3),len(w)+1):
            other[w[:j]]+=1
    stems=set()
    reused=0
    for group,estimated in zip(batch,pred,strict=True):
        pair,score=estimated
        forms.update(pair)
        p=commonprefix(pair)
        for (x,y),(v,seen) in zip(group,score,strict=True):
            assert {x.word,y.word}==set(pair) and x.prev!=y.prev and x.sid!=y.sid
            assert {x.prev,y.prev}.isdisjoint(pair)
            assert len(p)>=2 and max(map(len,pair))<=len(p)+3
            signed=v if x.word==pair[0] else tuple(-i for i in v)
            flags=[('zero_seen','one_seen','both_seen')[seen]]
            if end(x.prev)==end(y.prev):flags.append('equal_predecessor_ends')
            if v[0]!=v[1]:flags.append('whole_diff_last2')
            if end(x.word)==end(y.word):flags.append('target_ends_equal')
            if annotated(x,y):flags.append('annotated')
            if x.lemma==y.lemma and x.lemma:
                flags.append('same_lemma')
                if any(l not in pair and r not in pair for l,r in labels[x.lemma]):flags.append('familiar_lemma')
            if other[p]>sum(w in words for w in pair):flags.append('familiar_prefix')
            if len(x.word)!=len(y.word):flags.append('target_length_diff')
            if x.final==y.final:flags.append('same_final_role')
            if x.index==y.index:flags.append('same_index')
            if all(w in words for w in pair):flags.append('seen_both_targets_before')
            if v[4]==0:flags.append('echo_tied')
            q.add((tuple(sorted(pair)),tuple(sorted([x.prev,y.prev]))))
            for r in (x,y):
                slots_used[r.sid,r.index]+=1
                predecessors.add(r.prev)
            stems.add(p)
            out.append((tuple(sorted(pair)),flags,signed))
    stats=results(out)
    stats['counts']=dict(query_types=len(q),target_forms=len(forms),prefixes=len(stems),
        shared_forms=sum(n>1 for n in forms.values()),reused_slots=sum(n>1 for n in slots_used.values()),
        distinct_slots=len(slots_used),predecessors=len(predecessors))
    return out,stats


def evaluate(blocks,salt,guard):
    waiting=[]
    for h in (0,1):
        train=blocks[1-h::2]
        fit=Model([[(r.prev,r.word) for r in b] for b in train])
        test=[r for b in blocks[h::2] for r in b]
        for arm in ('surface','noun'):
            blind,truth,flow=offers(test,arm=='noun',[salt,h,arm],guard)
            pred=[]
            for pair,slots in blind:
                guard()
                pred.append((pair,fit.offer(pair,slots)))
            waiting.append((h,arm,flow,truth,pred,train))
        del fit
    # No grading until all blinded predictions in this language are frozen.
    result={}
    for arm in ('surface','noun'):
        directions=[]
        union=[]
        for h,t,flow,truth,pred,train in waiting:
            if t!=arm:continue
            rows,info=join(truth,pred,[r for b in train for r in b])
            if t=='noun':assert info['annotated']['comparisons']==len(rows)
            info['flow']=flow
            assert info['all']['pairs']==flow['retained_pairs']
            union.extend(rows)
            directions.append(info)
        pooled=results(union)
        m=pooled['all']['methods']
        enough=pooled['all']['pairs']>=30 and all(d['all']['pairs'] for d in directions)
        def val(d,k):return Fraction(d['all']['methods'][k]['mean'])
        passing=identity=False
        if enough:
            full=val(pooled,'whole')
            passing=full>=Fraction(3,5) and all(full-val(pooled,k)>Fraction(1,20) for k in ('echo','shuffle')) and all(val(d,'whole')>Fraction(1,2) for d in directions)
            identity=all(full>val(pooled,k) for k in ('last2','last1','one_one'))
        result[arm]=dict(directions=directions,pooled=pooled,
            shared_pairs=sum(d['all']['pairs'] for d in directions)-pooled['all']['pairs'],
            enough=bool(enough),threshold=passing,identity=identity)
    return result


def once():
    start=time.process_time()
    def guard():
        if time.process_time()-start>=60:raise TimeoutError
    out=ROOT/'reports/EXCHANGE_PRACTICE_COUNTS.json'
    result={}
    with out.open('x',encoding='ascii',newline='\n') as f:
        phase='static'
        try:
            assert sha256(Path(L.__file__).read_bytes()).hexdigest()=='80fe591c693637efc486b4ecc2153b39e2aeeeafcc8bab5fdb294cadea1e6d76'
            for lang,(name,size,pin,ns,nt) in SOURCES.items():
                phase=lang+' load'
                source=ROOT/'results'/'preparation'/name/'train2'/'body.bin'
                assert source.resolve()==source
                raw=source.read_bytes()
                assert len(raw)==size and sha256(raw).hexdigest()==pin
                blocks,i,j=project(raw,guard)
                del raw
                assert (i,j)==(ns,nt)
                phase=lang+' score'
                result[lang]=evaluate(blocks,lang,guard)
                result[lang]['edges']=sum(map(len,blocks))
                del blocks
                guard()
            result['pass']=all(result[l][a]['threshold'] and result[l][a]['identity']
                for l in SOURCES for a in ['surface','noun'])
            result['cpu']=time.process_time()-start
        except BaseException:
            result['incomplete']=phase
            f.write(json.dumps(result,sort_keys=True)+'\n')
            sys.exit(1)
        f.write(json.dumps(result,sort_keys=True)+'\n')
    print('complete')


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.argv[1:]==['once']
    once()

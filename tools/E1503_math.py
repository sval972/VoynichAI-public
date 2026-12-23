"""Source-defined interior spans, exact slot expectation and coherence counts."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations,permutations,product
from math import comb,fsum
from tools import E1502_math as prior
from tools import E1499_math as shuffle
UNIT='MantleCore'
combine=prior.combine


class SpanStructure(prior.Structure):
    def parse(self,word):
        if word in self.cache:return self.cache[word]
        if not set(word)<=self.alphabet or not self.bounds[self.root][0]<=len(word)<=self.bounds[self.root][1]:return None
        number,counts=self._bottom_up(word) if self.audit else self._recursive(word)
        if number>1:raise ValueError('Ambiguous span derivation; refuse rather than choose')
        result=tuple((nt,i,start,end,n) for (nt,i,start,end),n in sorted(counts.items())) if number else None
        self.cache[word]=result;return result

    def _recursive(self,word):
        @lru_cache(None)
        def ntparse(nt,start,end):
            if not self.bounds[nt][0]<=end-start<=self.bounds[nt][1]:return 0,Counter()
            total=0;chosen=Counter()
            for alt,rhs in enumerate(self.rules[nt]):
                @lru_cache(None)
                def seq(at,cursor):
                    if at==len(rhs):return (1,Counter()) if cursor==end else (0,Counter())
                    token=rhs[at]
                    if not token[0].isupper():
                        following=cursor+len(token)
                        return seq(at+1,following) if following<=end and word.startswith(token,cursor) else (0,Counter())
                    number=0;first=Counter();lo,hi=self.bounds[token]
                    for stop in range(cursor+lo,min(end,cursor+hi)+1):
                        n,head=ntparse(token,cursor,stop)
                        if not n:continue
                        m,tail=seq(at+1,stop)
                        if not m:continue
                        if not number:first=combine(head,tail)
                        number=min(2,number+n*m)
                        if number==2:break
                    return number,first
                number,derivation=seq(0,start)
                if number:
                    if not total:chosen=derivation.copy();chosen[nt,alt,start,end]+=1
                    total=min(2,total+number)
                    if total==2:break
            return total,chosen
        return ntparse(self.root,0,len(word))

    def _bottom_up(self,word):
        chart={};n=len(word)
        for nt in self.order:
            table={}
            for start in range(n+1):
                for alt,rhs in enumerate(self.rules[nt]):
                    states={start:(1,Counter())}
                    for token in rhs:
                        following={}
                        for cursor,(number,counts) in states.items():
                            if token[0].isupper():
                                options=[(end,m,more) for end,(m,more) in chart[token].get(cursor,{}).items()]
                            else:
                                end=cursor+len(token);options=[(end,1,Counter())] if end<=n and word.startswith(token,cursor) else []
                            for end,m,more in options:
                                old=following.get(end)
                                following[end]=(min(2,(old[0] if old else 0)+number*m),old[1] if old else combine(counts,more))
                        states=following
                    for end,(number,counts) in states.items():
                        old=table.get((start,end));chosen=old[1] if old else counts.copy()
                        if old is None:chosen[nt,alt,start,end]+=1
                        table[start,end]=(min(2,(old[0] if old else 0)+number),chosen)
            by_start=defaultdict(dict)
            for (start,end),value in table.items():by_start[start][end]=value
            chart[nt]=by_start
        return chart[self.root].get(0,{}).get(n,(0,Counter()))


def feature(word,structure):
    parsed=structure.parse(word)
    if parsed is None:return dict(reason='OUTSIDE_NORMAL_STRUCTURE',block=None,spans=[])
    spans=[(start,end,n) for nt,i,start,end,n in parsed if nt==UNIT]
    occurrences=sum(n for start,end,n in spans)
    if occurrences==0:return dict(reason='ZERO_MANTLECORE',block=None,spans=[])
    if occurrences!=1:return dict(reason='MULTIPLE_MANTLECORE',block=None,spans=spans)
    start,end,n=spans[0];block=word[start:end]
    return dict(reason='ELIGIBLE' if len(block)>=2 else 'SHORT_MANTLECORE',block=block if len(block)>=2 else None,spans=spans)


def within_one(a,b,audit):
    if abs(len(a)-len(b))>1:return False
    if audit:
        if len(a)==len(b):return sum(x!=y for x,y in zip(a,b,strict=True))<=1
        short,long=sorted((a,b),key=len)
        return any(long[:i]+long[i+1:]==short for i in range(len(long)))
    i=j=changes=0
    while i<len(a) and j<len(b):
        if a[i]==b[j]:i+=1;j+=1;continue
        changes+=1
        if changes>1:return False
        if len(a)<=len(b):j+=1
        if len(b)<=len(a):i+=1
    return changes+(len(a)-i)+(len(b)-j)<=1


def predicate(words,features,audit):
    blocks=[f['block'] for f in features]
    @lru_cache(None)
    def close(left,right):return int(not within_one(words[left],words[right],audit))
    def event(left,right):
        if blocks[left] is None or blocks[left]!=blocks[right]:return 0
        return close(min(left,right),max(left,right))
    return event


def line_hits(states,event,audit):
    if audit:return sum(event(states[j],states[i]) for j in range(len(states)) for i in range(j+1,len(states)))
    return sum(event(a,b) for a,b in combinations(states,2))


def groups(rows,states,features,event,audit):
    result=defaultdict(lambda:[0,0,0,0])
    for row,current in zip(rows,states,strict=True):
        assert len(current)==len(row['states'])
        n=sum(features[i]['block'] is not None for i in current);r=result[row['group']]
        r[0]+=line_hits(current,event,audit);r[1]+=comb(len(current),2);r[2]+=comb(n,2);r[3]+=1
    return dict(result)


def rate(gs,audit):
    return fsum(float(Fraction(1000*v[0],v[1])) if audit else 1000*v[0]/v[1] for g,v in sorted(gs.items()))/len(gs)


def mobility(rows,table,features,event,audit):
    mobile=set();witnesses=[]
    for key,slots in table.items():
        witness=None
        for n,(i,j) in enumerate(slots):
            for k,l in slots[n+1:]:
                assert i!=k and j==l
                a,b=rows[i]['states'],rows[k]['states']
                if a[j]==b[l]:continue
                aa=list(a);bb=list(b);aa[j],bb[l]=bb[l],aa[j]
                delta=line_hits(aa,event,audit)+line_hits(bb,event,audit)-line_hits(a,event,audit)-line_hits(b,event,audit)
                if delta:
                    mobile.update((i,k))
                    if witness is None:witness=dict(cell=list(key),lines=[rows[i]['source_index'],rows[k]['source_index']],delta=delta)
        if witness is not None:witnesses.append(witness)
    eligible_pairs={}
    for row in rows:
        n=sum(features[w]['block'] is not None for w in row['states']);eligible_pairs[row['source_index']]=comb(n,2)
    return dict(mobile_lines=len(mobile),mobile_groups=len({rows[i]['group'] for i in mobile}),witnesses=witnesses,
        opportunities=sum(eligible_pairs.values()),opportunity_groups=len({r['group'] for r in rows if eligible_pairs[r['source_index']]>0}))


def exact_expectation(rows,table,event,audit,budget=lambda:None):
    pools={key:[rows[i]['states'][j] for i,j in slots] for key,slots in table.items()};lookup={slot:key for key,slots in table.items() for slot in slots}
    cache={};expected=defaultdict(Fraction);per_line=[]
    for i,row in enumerate(rows):
        budget();terms=[]
        for j,k in combinations(range(len(row['states'])),2):
            a,b=lookup[i,j],lookup[i,k];assert a!=b
            key=(a,b)
            if key not in cache:
                left,right=pools[a],pools[b]
                if audit:numerator=sum(event(x,y) for x in left for y in right)
                else:numerator=sum(nx*ny*event(x,y) for x,nx in Counter(left).items() for y,ny in Counter(right).items())
                cache[key]=Fraction(numerator,len(left)*len(right))
            terms.append(cache[key])
        value=sum(terms,Fraction());expected[row['group']]+=value;per_line.append(str(value))
    return dict(expected),per_line


def selfcheck(audit):
    rules={'NormalWord':[['Crust','MantleCore','Crust'],[]],'Crust':[['q'],[]],'MantleCore':[['A','A']],'A':[['a'],['b']]}
    structure=SpanStructure(rules,'NormalWord',audit);other=SpanStructure(rules,'NormalWord',not audit);counts_only=prior.Structure(rules,'NormalWord',audit)
    for length in range(5):
        for chars in product('abq',repeat=length):
            word=''.join(chars);spans=structure.parse(word);assert spans==other.parse(word)
            if spans is None:assert counts_only.parse(word) is None;continue
            projection=Counter()
            for nt,i,start,end,n in spans:
                assert 0<=start<=end<=len(word);projection[nt,i]+=n
            assert tuple((nt,i,n) for (nt,i),n in sorted(projection.items()))==counts_only.parse(word)
    assert feature('qabq',structure)==dict(reason='ELIGIBLE',block='ab',spans=[(1,3,1)])
    assert feature('',structure)['reason']=='ZERO_MANTLECORE' and feature('x',structure)['reason']=='OUTSIDE_NORMAL_STRUCTURE'
    multiple=SpanStructure({'NormalWord':[['MantleCore','MantleCore']],'MantleCore':[['aa']]},'NormalWord',audit)
    assert feature('aaaa',multiple)['reason']=='MULTIPLE_MANTLECORE'
    short=SpanStructure({'NormalWord':[['MantleCore']],'MantleCore':[['a']]},'NormalWord',audit)
    assert feature('a',short)['reason']=='SHORT_MANTLECORE'
    try:SpanStructure({'NormalWord':[['A'],['a']],'A':[['a']]},'NormalWord',audit).parse('a')
    except ValueError:pass
    else:raise AssertionError('ambiguous span refused')
    small=[''.join(p) for n in range(4) for p in product('ab',repeat=n)]
    for a,b in product(small,repeat=2):assert within_one(a,b,audit)==within_one(a,b,not audit)==within_one(b,a,audit)
    assert within_one('aa','qaa',audit) and not within_one('aa','qaaq',audit) and within_one('aa','aa',audit)
    words=['aa','qaaq','ab','qabq'];features=[feature(w,structure) for w in words];event=predicate(words,features,audit)
    assert event(0,1)==event(2,3)==1 and event(0,0)==event(0,2)==0
    rows=[dict(source_index=0,group='owned',states=[0,1],lengths=[2,4]),dict(source_index=1,group='owned',states=[2,3],lengths=[2,4])]
    table=shuffle.cells(rows);assert mobility(rows,table,features,event,audit)['mobile_lines']==2
    expect,_=exact_expectation(rows,table,event,audit);assert expect=={'owned':Fraction(1)}
    refs=[]
    for left,right in product(permutations((0,2)),permutations((1,3))):
        states=[[left[i],right[i]] for i in range(2)];gs=groups(rows,states,features,event,audit);refs.append(gs['owned'][0])
        assert gs['owned'][1]==2
    assert Fraction(sum(refs),len(refs))==expect['owned'] and rate(groups(rows,[r['states'] for r in rows],features,event,audit),audit)==1000.
    for seed in range(25):assert shuffle.draw(rows,table,seed,audit)==shuffle.draw(rows,table,seed,not audit)
    for ids in product(range(4),repeat=4):assert line_hits(ids,event,audit)==line_hits(ids[::-1],event,audit)==line_hits(ids,event,not audit)
    lifted=Counter(tuple(p) for p in permutations((0,0,1)));assert len(set(lifted.values()))==1
    return dict(independent_span_parses=True,original_count_projection=True,empty_multiple_short_outside=True,
        ambiguity_refused=True,insertion_deletion_substitution_threshold=True,pair_symmetry=True,
        within_line_order_invariant=True,exact_conditional_expectation=True,finite_uniform_cell_enumeration=True,
        full_original_denominator=True,mobile_transposition_witness=True,independent_shuffle_replay=True,duplicate_lift_uniform=True)

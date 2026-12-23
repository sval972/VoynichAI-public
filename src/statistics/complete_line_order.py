"""Finite labeled-line order laws with exact normalized probabilities."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import permutations
from math import fsum,log2
import random

MODELS=('INVENTORY','LENGTH','WORD_STATE')

def blocks(lines,eligibility,representation):
    if representation not in ('EVA','STA'):raise ValueError('Unknown representation')
    byid={};indices={}
    for index,r in lines:
        if r['split']!='train':raise ValueError('Non-TRAIN')
        if r['locus_id'] in byid:raise ValueError('Duplicate locus')
        byid[r['locus_id']]=r;indices[r['locus_id']]=index
    if {e['locus'] for e in eligibility}!=set(byid) or len(eligibility)!=len(byid):raise ValueError('Eligibility identity mismatch')
    edges={};incoming=set()
    for e in eligibility:
        if not e['eligible']:continue
        a=byid[e['locus']];b=byid[e['next_locus']]
        pa,na=a['locus_id'].rsplit('.',1);pb,nb=b['locus_id'].rsplit('.',1)
        if not (pa==pb==a['page']==b['page'] and int(nb)==int(na)+1
                and a['folio_group']==b['folio_group'] and a['source_sha256']==b['source_sha256']
                and b['source_line_start']>a['source_line_end']
                and not a['paragraph_end'] and not b['paragraph_start']):raise ValueError('Invalid admitted edge')
        edges[e['locus']]=e['next_locus'];incoming.add(e['next_locus'])
    starts=sorted(set(byid)-incoming,key=lambda s:(s.rsplit('.',1)[0],int(s.rsplit('.',1)[1])))
    result=[];chains=[];leftovers=[];visited=set()
    for start in starts:
        chain=[start]
        while chain[-1] in edges:chain.append(edges[chain[-1]])
        if visited.intersection(chain):raise ValueError('Repeated/cyclic chain')
        visited.update(chain);chains.append(chain)
        used=len(chain)//4*4;leftovers.extend(chain[used:])
        for offset in range(0,used,4):
            names=chain[offset:offset+4];rows=[]
            for name in names:
                r=byid[name];words=[tuple(w) for w in r['tokens' if representation=='EVA' else 'units']]
                if len(words)<3 or any(not w for w in words):raise ValueError('Ineligible line words')
                rows.append(dict(locus=name,source_index=indices[name],words=words,
                    paragraph_start=r['paragraph_start'],paragraph_end=r['paragraph_end'],
                    source_sha256=r['source_sha256']))
            result.append(dict(id=start+'|'+names[0],group=byid[start]['folio_group'],page=byid[start]['page'],lines=rows))
    if visited!=set(byid):raise ValueError('Unvisited line')
    return result,dict(chains=chains,leftover_loci=leftovers)

def order_law(block):
    rows=block['lines']
    if len(rows)!=4:raise ValueError('Four lines required')
    fixed={i for i,r in enumerate(rows) if r['paragraph_start'] or r['paragraph_end']}
    words=[{tuple(w) for w in r['words']} for r in rows];lengths=[len(r['words']) for r in rows]
    data=[]
    for order in permutations(range(4)):
        if any(order[i]!=i for i in fixed):continue
        pairs=list(zip(order,order[1:]))
        s=sum(len(words[a]&words[b]) for a,b in pairs)
        d=sum(abs(lengths[a]-lengths[b]) for a,b in pairs)
        weights=dict(INVENTORY=F(1),LENGTH=F(2)**(-d),WORD_STATE=F(2)**(s-d))
        data.append(dict(order=list(order),S=s,D=d,weights=weights))
    sums={m:sum(r['weights'][m] for r in data) for m in MODELS}
    for r in data:
        r['p']={m:str(r['weights'][m]/sums[m]) for m in MODELS}
        del r['weights']
    return dict(id=block['id'],group=block['group'],page=block['page'],orders=data,
        variable_S=len({r['S'] for r in data})>1,
        fixed_positions=sorted(fixed))

def readiness(laws):
    allgroups=Counter(r['group'] for r in laws)
    variable=Counter(r['group'] for r in laws if r['variable_S'])
    return dict(blocks=len(laws),physical_groups=len(allgroups),group_blocks=dict(sorted(allgroups.items())),
        variable_blocks=sum(variable.values()),variable_groups=len(variable),variable_group_blocks=dict(sorted(variable.items())),
        deterministic_blocks=sum(len(r['orders'])==1 for r in laws),
        ready=len(laws)>=10 and len(allgroups)>=5 and sum(variable.values())>=5 and len(variable)>=3)

def gain(a,b):
    ratio=F(a)/F(b);return (log2(ratio.numerator)-log2(ratio.denominator))/4

def summarize(laws):
    bygroup=defaultdict(list);block_scores=[]
    for law in laws:
        observed=next(r for r in law['orders'] if r['order']==[0,1,2,3])
        g=dict(word_over_length=gain(observed['p']['WORD_STATE'],observed['p']['LENGTH']),
            length_over_inventory=gain(observed['p']['LENGTH'],observed['p']['INVENTORY']))
        expect={m:sum(F(r['p'][m])*r['S'] for r in law['orders']) for m in MODELS}
        score=dict(id=law['id'],group=law['group'],gains=g,observed_S=observed['S'],expected_S={m:str(v) for m,v in expect.items()})
        block_scores.append(score);bygroup[law['group']].append(score)
    groups=[]
    for group,rs in sorted(bygroup.items()):
        groups.append(dict(group=group,n=len(rs),gains={k:fsum(r['gains'][k] for r in rs)/len(rs) for k in rs[0]['gains']},
            observed_S=sum(r['observed_S'] for r in rs),expected_S={m:str(sum(F(r['expected_S'][m]) for r in rs)) for m in MODELS}))
    rng=random.Random(1115);draws={k:[] for k in groups[0]['gains']}
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups]
        for k in draws:draws[k].append(fsum(g['gains'][k] for g in chosen)/len(chosen))
    gains={}
    for k,values in draws.items():
        ordered=sorted(values)
        def quantile(q):
            index=q*1999;i=int(index);return ordered[i]+(index-i)*(ordered[i+1]-ordered[i])
        gains[k]=dict(equal_group=fsum(g['gains'][k] for g in groups)/len(groups),
            pooled=fsum(r['gains'][k] for r in block_scores)/len(block_scores),low=quantile(.025),high=quantile(.975))
    primary=gains['word_over_length']['equal_group']>.01 and gains['word_over_length']['low']>0
    return dict(groups=groups,block_scores=block_scores,gains=gains,primary=primary,
        observed_S=sum(r['observed_S'] for r in block_scores),
        expected_S={m:str(sum(F(r['expected_S'][m]) for r in block_scores)) for m in MODELS})

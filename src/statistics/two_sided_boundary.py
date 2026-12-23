"""Exact two-sided spelling contexts for E1114; no probability fitting."""
from collections import Counter,defaultdict
from src.statistics.conditional_layout import distribution
from src.statistics.q_prefix_conditioning import CELLS

def collect(lines,representation):
    if representation not in ('EVA','STA'):raise ValueError('Unknown representation')
    q,y=('q','y') if representation=='EVA' else ('D1','A2')
    tables=defaultdict(Counter);groups={};ledger=[];seen=set()
    for source_index,r in lines:
        if r['split']!='train':raise ValueError('Non-TRAIN record')
        words=[tuple(w) for w in r['tokens' if representation=='EVA' else 'units']]
        if len(words)<3 or any(not w for w in words):raise ValueError('Ineligible line')
        for i in range(1,len(words)):
            identity=(r['locus_id'],i)
            if identity in seen:raise ValueError('Duplicate occurrence')
            seen.add(identity)
            left,right=words[i-1],words[i];hasq=right[0]==q
            base=right[1:] if hasq else right
            prefix=left[:-1];hasy=left[-1]==y
            role='SECOND' if i==1 else ('LAST' if i==len(words)-1 else 'INTERIOR')
            e=dict(source_index=source_index,locus=r['locus_id'],index=i,page=r['page'],group=r['folio_group'],
                left_prefix=prefix,right_base=base,left=left,right=right,role=role,q=hasq,y=hasy,excluded=not base)
            ledger.append(e)
            if not base:continue
            context=(r['page'],prefix,base,role)
            if context in groups and groups[context]!=r['folio_group']:raise ValueError('Group inconsistency')
            groups[context]=r['folio_group']
            cell=('last_' if hasy else 'interior_')+('m' if hasq else 'r')
            tables[context][cell]+=1
    strata=[]
    for context,counts in sorted(tables.items()):
        full={c:counts[c] for c in CELLS};lo,weights,den,mean=distribution(full)
        strata.append(dict(context=context,group=groups[context],counts=full,n=sum(full.values()),variable=len(weights)>1))
    return strata,ledger

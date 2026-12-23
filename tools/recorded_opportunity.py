"""E2416 count-only admission. No text or scores."""
from collections import Counter,defaultdict
from itertools import combinations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from adjacent_ordinal import design, check_join, need
OUT=ROOT/'reports/E2416'
CATEGORIES=['absent','structural','marked','other_damage','strict']
def write(name,value):
    OUT.mkdir(exist_ok=True)
    with (OUT/name).open('x',encoding='utf8') as f:
        json.dump(value,f,indent=1,sort_keys=True,allow_nan=False)

def collect():
    d,prior=design()
    it,zl=d['IT'],d['ZL']
    rank={}
    per=defaultdict(list)
    for x in it.values():
        per[x['side']].append((x['source_lines'][0],x['address']))
        need(not x['uncertain'])
    for v in per.values():
        need(len(set(t for t,k in v))==len(v))
        for j,(_,k) in enumerate(sorted(v)):
            rank[k]=j/max(1,len(v)-1)
    losses=defaultdict(Counter)
    raw_flags=defaultdict(Counter)
    strata=defaultdict(list)
    totals=defaultdict(Counter)
    kept={}
    labels={}
    for k,x in it.items():
        if x['rule']!='strict':continue
        n=x['slots']
        need(x['usable']==list(range(n)) and n>=3)
        y=zl.get(k)
        if y:
            check_join(x,y)
            need(bool(y['uncertain'])==('uncertain_space' in y['flags']))
        c=('absent' if y is None else 'structural' if y['rule'] not in ('strict','uncertain') else
           'marked' if y['uncertain'] else 'strict' if y['rule']=='strict' else 'other_damage')
        for level in ['all','split/'+x['split'],'sheet/'+x['sheet'],'section/'+(x['section'] or 'unknown'),'fold/'+str(x['fold'])]:
            totals[level][c]+=1
            losses[level][c]+=n-1
        if c!='strict' and y:
            for f in set(y['flags'])|{'rule/'+y['rule']}:
                raw_flags[f]['rows']+=1
                raw_flags[f]['links']+=n-1
            if y['uncertain'] and c=='structural':
                raw_flags['structural_and_marked']['rows']+=1
                raw_flags['structural_and_marked']['links']+=n-1
        if c in ['structural','absent']:continue
        kept[k]=x
        labels[k]=int(c=='marked')
        strata[(x['side'],x['kind'],n)].append(k)
    need(totals['all']==Counter(structural=39,marked=1077,strict=1090,other_damage=306))
    need(sum(losses['all'].values())==19502 and sum(losses['all'][k] for k in CATEGORIES[:-1])==
         prior['strict']['IT']['loss']['all']['no_window']==11811)
    pairs=[]
    support=defaultdict(Counter)
    sheets=defaultdict(set)
    faces=defaultdict(set)
    for key,ids in sorted(strata.items()):
        ids.sort(key=lambda k:kept[k]['source_lines'][0])
        positive=sum(labels[k] for k in ids)
        negative=len(ids)-positive
        if not positive*negative:continue
        these=[(i,j) for i,j in combinations(ids,2) if labels[i]!=labels[j]]
        need(len(these)==positive*negative)
        pairs+=these
        x=kept[ids[0]]
        need(all(all(kept[i][f]==x[f] for f in ('side','kind','slots','sheet','fold','split','group')) for i in ids))
        for level in ['all','split/'+x['split'],'sheet/'+x['sheet'],'section/'+(x['section'] or 'unknown'),'fold/'+str(x['fold'])]:
            support[level].update(dict(pairs=len(these),strata=1,lines=len(ids),positive=positive,
                                       windows=len(ids)*(key[2]-1),disjoint=min(positive,negative)))
            sheets[level].add(x['sheet'])
            faces[level].add(x['side'])
    for level in support:
        support[level].update(dict(sheets=len(sheets[level]),faces=len(faces[level])))
    need(len(pairs)==len(set(pairs))==3035 and support['all']['disjoint']==663 and
         support['all']['strata']==334 and support['all']['sheets']==43)
    need({kept[i]['fold'] for i,j in pairs}==set(range(5)))
    need(len({k for pair in pairs for k in pair})==support['all']['lines'])
    result=dict(rows=totals,links=losses,overlap=raw_flags,support=support)
    return result,kept,rank,labels,pairs

if __name__=='__main__':
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__)
    summary,*_=collect()
    write('opportunity.json',summary)
    for series in summary:
        print(series,summary[series].get('all',summary[series]))
    for k,v in summary['support'].items():
        if k.startswith(('split/','fold/')):print(k,v)

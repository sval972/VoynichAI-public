"""Eligibility based on frozen layout and local intact indices, without comparisons of spellings."""
import sys,json,re
from collections import Counter,defaultdict
from pathlib import Path
from itertools import groupby
from dataclasses import dataclass,replace,asdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance_scope as src
from sheet_pair_input import need,admission
OUT=src.ROOT/'reports/paragraph_distance'

@dataclass(frozen=True)
class Row:
    view:str
    page:str
    sheet:str
    label:str
    number:int
    n:int
    ids:tuple
    opening:bool
    end:bool
    zone:tuple
    ok:bool
    loc:str
    serial:int
    gap:int
    @property
    def key(self):
        return self.page,self.number

def project(rows,include=False):
    lines=[]
    bank={}
    for r,h,_ in rows:
        raw=r['raw_text']
        tags=r['inline_annotations']
        start,stop=r['paragraph_start'],r['paragraph_end']
        need(start==('<%>' in raw) and stop==('<$>' in raw) and tags==re.findall(r'<([^<>]*)>',raw))
        rule,ids=admission(r)
        n=len(r['segments'])
        ids=tuple(i for i in ids if 0<i<n-1)
        clean=(rule not in ('locator','interruption','annotation')
               and raw.startswith('<%>')==start and raw.endswith('<$>')==stop
               and tags.count('%')<=1 and tags.count('$')<=1)
        zone=(r['locus_type'],r['transcriber'],*(r['effective_variables'].get(t) for t in 'IHL'))
        x=Row(r['source_id'],r['page'],h,r['split'],r['locus_number'],n,ids,start,stop,
              zone,clean,r['locator'],r['_serial'],r['source_line_start'])
        lines.append(x)
        if include:
            bank[x.view,x.key]=tuple(r['segments'][i] for i in ids)
    return lines,bank

def status(x,y):
    if x.page!=y.page or x.view!=y.view or x.serial+1!=y.serial or x.number+1!=y.number:
        return 'gap'
    if not x.ok or not y.ok or y.loc not in ('+','*'):
        return 'placement'
    if x.zone!=y.zone:
        return 'zone'
    return ('break' if x.end else 'inside') if x.end==y.opening else 'orphan'

def reason(t):
    labels=[status(x,y) for x,y in zip(t,t[1:])]
    for e in ['gap','placement','zone','orphan']:
        if e in labels:
            return e
    if labels.count('break')!=1:
        return 'no mark' if 'break' not in labels else 'multiple marks'
    if min(len(x.ids) for x in t[::2])<2:
        return 'short interior'
    return 'kept'

def orient(t):
    i=next(j for j,x in enumerate(t[:-1]) if x.end)
    return ('later' if i<2 else 'earlier'),t[i].key

def scan(rows):
    windows=[]
    stats=Counter()
    joins={}
    possible={}
    for _,part in groupby(sorted(rows,key=lambda x:(x.page,x.serial)),key=lambda x:x.page):
        b=list(part)
        for x,y in zip(b,b[1:]):
            if x.number+1==y.number:
                joins[x.key]=status(x,y)
        for i in range(len(b)-4):
            t=tuple(b[i:i+5])
            label=reason(t)
            stats[label]+=1
            if label=='kept':
                windows.append(t)
            if label in ('kept','no mark','multiple marks') and min(len(x.ids) for x in t[::2])>=2:
                possible[t[2].key]=tuple(int(x.end) for x in t[:-1])
    return windows,stats,joins,possible

def summary(windows):
    sheets=Counter(t[2].sheet for t in windows)
    marks=Counter(orient(t)[1] for t in windows)
    use=Counter(x.key for t in windows for x in t[::2])
    allrows=Counter(x.key for t in windows for x in t)
    info=defaultdict(Counter)
    for t in windows:
        a,c,b=t[::2]
        z=a if orient(t)[0]=='earlier' else b
        for tag,x in [('center',c),('same',z),('across',b if z==a else a)]:
            info[tag].update(width=x.n,intact=len(x.ids),lost=x.n-2-len(x.ids),opening=x.opening,
                             ending=x.end,left_intact=1 in x.ids,right_intact=x.n-2 in x.ids)
    return dict(windows=len(windows),sheets=len(sheets),sides=len({t[2].page for t in windows}),
                marks=len(marks),rows=len(allrows),scored_rows=len(use),shared_rows=sum(n>1 for n in use.values()),
                largest_sheet=max(sheets.values(),default=0),largest_mark=max(marks.values(),default=0),roles=info)

def inventory(rows):
    result={}
    design={}
    joins=[]
    possible=[]
    kept=[]
    for w in ('IT','ZL'):
        view=[r for r in rows if r.view==w]
        wins,losses,j,v=scan(view)
        joins.append(j)
        possible.append(v)
        kept.append({t[2].key:t for t in wins})
        summary_table={}
        for label in ('all','train','validation'):
            for side in ('both','earlier','later'):
                z=[t for t in wins if (label=='all' or t[2].label==label) and (side=='both' or orient(t)[0]==side)]
                summary_table[label+'-'+side]=summary(z)
        # Only development layout and continuity. Never persist archive row IDs or source offsets.
        result[w]=dict(counts=summary_table,attrition=losses,joins=Counter(j.values()))
        design[w]=[]
        for _,block in groupby(sorted(view,key=lambda x:(x.page,x.serial)),key=lambda x:x.page):
            old=None
            offset=0
            for x in block:
                offset+=1 if old is None or x.serial==old+1 else 2
                old=x.serial
                design[w].append(asdict(replace(x,serial=offset,gap=0)))
    def equalset(a,b):
        return Counter(a[k]+'/'+b[k] for k in a.keys()&b.keys())
    pairs=equalset(*joins)
    overlap=possible[0].keys()&possible[1].keys()
    shared=kept[0].keys()&kept[1].keys()
    common=[k for k in shared if possible[0][k]==possible[1][k]]
    disagreements=[list(k)+[joins[0][k],joins[1][k]] for k in sorted(joins[0].keys()&joins[1].keys())
                   if {joins[0][k],joins[1][k]}=={'inside','break'}]
    changed=set(tuple(t[:2]) for t in disagreements)
    involved=lambda tables:{x.key for a in tables for t in a.values() for x in t[:-1]}
    result['comparison']=dict(join_status=pairs,joint_geometry=len(overlap),
        geometry_equal=sum(possible[0][k]==possible[1][k] for k in overlap),
        joint_window=len(shared),identical_mark=len(common),
        eligible_change_either=len(changed&involved(kept)),
        eligible_change_both=len(changed&involved([dict((k,v[k]) for k in shared) for v in kept])),
        same_direction=sum(orient(kept[0][k])[0]==orient(kept[1][k])[0] for k in shared),
        sides=len({k[0] for k in common}),sheets=len({kept[0][k][2].sheet for k in common}),
        widths_equal=sum(all(x.n==y.n for x,y in zip(kept[0][k][::2],kept[1][k][::2])) for k in common),
        ids_equal=sum(all(x.ids==y.ids for x,y in zip(kept[0][k][::2],kept[1][k][::2])) for k in common))
    return result,design,disagreements

def save(name,value):
    OUT.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(value,indent=1,sort_keys=True,allow_nan=False)+'\n').encode()
    with (OUT/(name+'.json')).open('xb') as f:
        f.write(raw)

if __name__=='__main__':
    if sys.argv[1:]!=['count'] or not __debug__:
        raise SystemExit(2)
    result,geometry,disputes=inventory(project(src.read())[0])
    for w in ('IT','ZL'):
        line=result[w]
        print(w,line['attrition'],line['joins'])
        for k,s in line['counts'].items():
            print(k,s['windows'],s['sheets'],s['marks'])
    print(result['comparison'])
    save('inventory',result)
    save('geometry',geometry)
    save('discordant_joins',disputes)

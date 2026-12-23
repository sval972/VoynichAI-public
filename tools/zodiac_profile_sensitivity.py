"""Profile-set demand certificates from already published pooled E2315 inventories."""
import json
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from src.corpus.atomic_units import UnitMap
from tools.panel_list_bounds import profile
from tools.reader_vote_address import CROSS

ROOT = Path('data/raw/E008_sources')
STA = {w: UnitMap.read(ROOT / f'STA-{v}_def.bit') for w,v in [('IT','EvaT'),('ZL','Eva')]}
FSG = [tuple(x.split('/')) for x in
       ('4/q O/o 8/d G/y 2/s E/l R/r T/ch S/sh H/t P/p D/k F/f HZ/cth PZ/cph DZ/ckh FZ/cfh '
        'A/a C/e I/i IE/il IIE/iil IIIE/iiil IR/ir IIR/iir IIIR/iiir L/n N/in M/iin IIIL/iiin '
        'IM/iiin K/m IK/im IIK/iim IIIK/iiim Y/x V/v').split()]


def parses(word, table):
    @cache
    def suffix(i):
        if i == len(word):
            return {()}
        return {units+tail for spelling,units in table if word.startswith(spelling,i)
                for tail in suffix(i+len(spelling))}
    return suffix(0)


@cache
def partitions(n, mx):
    if n==0: return {()}
    return {(k,)+tail for k in range(1,min(n,mx)+1) for tail in partitions(n-k,k)}


@cache
def options(word, witness, kind, divided):
    tables = list(STA.values()) if witness=='AGREE' else [STA[witness]]
    profiles=set()
    if kind=='STA':
        for table in tables:
            if divided:
                # All legal raw divisions, including the unbroken word.
                # Any unmapped piece could be unknown in the underlying stock.
                edges=[]
                for a in range(len(word)):
                    for b in range(a+1,len(word)+1):
                        piece=word[a:b]
                        try: units,_=table.encode(piece)
                        except ValueError: return frozenset()
                        edges.append((piece,tuple(units)))
                profiles.update(map(profile,parses(word,set(edges))))
            else:
                try: units,_=table.encode(word)
                except ValueError: return frozenset()
                profiles.add(profile(units))
    elif kind in ('FSG','GC'):
        entries=list(FSG if kind=='FSG' else CROSS.items())
        # An unrecorded interior boundary could isolate an unmapped piece,
        # in which case this scoped chart cannot assign the caption a profile.
        if divided and any(ch not in {sp for _,sp in entries} for ch in word):
            return frozenset()
        profiles.update(map(profile,parses(word,[(sp,tuple(raw)) for raw,sp in entries])))
    elif kind=='whole-table union':
        for name in ('GC','FSG','STA'):
            s=options(word,witness,name,divided)
            if not s:return frozenset()
            profiles.update(s)
        profiles.add(profile(word))
        for t in tables:
            edges=[(r.spelling,(r.code,)) for r in t.rules]
            profiles.update(map(profile,parses(word,edges)))
        if 'j' in word:
            profiles.update(map(profile,parses(word,[(sp,tuple(raw)) for raw,sp in FSG+[('D','j')]])))
    elif kind=='mixed relaxation':
        # Keep every integer partition of each reachable unit length; forgetting
        # identity gives a superset of even the independently origin-tagged parses.
        if not options(word,witness,'whole-table union',divided):return frozenset()
        edges={(sp,len(u)) for u,sp in FSG+[('D','j')]}
        edges.update((sp,1) for sp in CROSS.values())
        edges.update((r.spelling,1) for t in tables for r in t.rules)
        edges.update((ch,1) for ch in word)
        lens=[set() for _ in range(len(word)+1)];lens[0].add(0)
        for i in range(len(word)):
            for sp,n in edges:
                if word.startswith(sp,i):
                    lens[i+len(sp)].update(k+n for k in lens[i])
        profiles.update(p for n in lens[-1] for p in partitions(n,n))
    else:raise ValueError(kind)
    return frozenset(profiles)


def page_bounds(prior,mode):
    pages=prior['all_eight']['pages']
    lo=dict.fromkeys(pages,0);hi=dict.fromkeys(pages,194)
    for g in prior.values():
        for q in g['measurements'][mode].values():
            for p,miss in zip(g['pages'],q['per_page'],strict=True):
                lo[p]=max(lo[p],miss)
                hi[p]=min(hi[p],miss+sum(q['optimal_inventory'].values()))
    for _ in range(100):
        old=(lo.copy(),hi.copy())
        for g in prior.values():
            pp=g['pages'];total=g['measurements'][mode]['1']['observed']
            for p in pp:
                lo[p]=max(lo[p],total-sum(hi[v] for v in pp if p!=v))
                hi[p]=min(hi[p],total-sum(lo[v] for v in pp if p!=v))
                assert lo[p]<=hi[p]
        if old==(lo,hi):break
    return lo


def demands(stocks):
    valid={s for g,t,items in stocks for s,n in items if s}
    univ=set().union(*valid)
    candidates=valid|{frozenset([p]) for p in univ}|{frozenset(univ)}
    candidates.update(frozenset(p for p in univ if sum(p)==k) for k in {sum(p) for p in univ})
    out={}
    for S in candidates:
        if not S:continue
        floor=0
        for g,t,items in stocks:
            vol=sum(n for _,n in items)
            contained=[n for s,n in items if s and s<=S]
            q=sum(contained)
            floor=max(floor,(q+g-1)//g,max(contained,default=0),t-(vol-q))
        if floor:out[S]=floor
    return out


def certificate(bounds):
    # Every list below partitions a subset of the profile universe. Pick the
    # strongest checked witness. No claim of optimizing all possible demands.
    singles={S:v for S,v in bounds.items() if len(S)==1}
    best=list(singles)
    for order in (lambda s:(-bounds[s],len(s)),lambda s:(len(s),-bounds[s]),
                  lambda s:(-bounds[s]/len(s),len(s))):
        used=set();allocation=[]
        for s in sorted(bounds,key=lambda s:(order(s),sorted(s))):
            if s&used or bounds[s]<sum(v for p,v in singles.items() if p<=s):continue
            allocation.append(s);used.update(s)
        allocation.extend(p for p in singles if not used&p)
        if sum(bounds[s] for s in allocation)>sum(bounds[s] for s in best):best=allocation
    assert len(set().union(*best))==sum(map(len,best))
    return sum(bounds[s] for s in best),[[sorted(s),bounds[s]] for s in best]


def calculate(witness,mode,kind):
    raw=Path(f'results/E2315/producer_{witness}.json').read_bytes()
    prior=json.loads(raw);low=page_bounds(prior,mode);stocks=[]
    for g in prior.values():
        for q in g['measurements'][mode].values():
            items=[(options(w,witness,kind,mode=='joined'),n) for w,n in q['optimal_inventory'].items()]
            gsize=len(g['pages'])
            covered=q['observed']-q['exceptions']
            t=max((covered+gsize-1)//gsize,max(low[p]-m for p,m in zip(g['pages'],q['per_page'],strict=True)))
            stocks.append((gsize,t,items))
    constraints=demands(stocks)
    floor,cert=certificate(constraints)
    # Find an explicit cover of these relaxed demands. This is no decoding
    # or manuscript-slot assignment. Recheck every inequality arithmetically.
    cap=Counter({next(iter(s)):v for s,v in constraints.items() if len(s)==1})
    while True:
        open_sets=[s for s,v in constraints.items() if sum(cap[p] for p in s)<v]
        if not open_sets:break
        benefit=Counter(p for s in open_sets for p in s)
        cap[min(benefit,key=lambda p:(-benefit[p],p))]+=1
    assert all(sum(cap[p] for p in s)>=v for s,v in constraints.items())
    q=prior['all_eight']['measurements'][mode]['1']
    items=stocks[0][2]
    return dict(pin=sha256(raw).hexdigest(),observed=q['observed'],profile_floor=floor,
                clear_panel_floor=max(low.values()),wildcard_stock=sum(n for s,n in items if not s),
                ambiguous_stock=sum(n for s,n in items if len(s)>1),cert=cert,
                checked_demands=len(constraints),relaxation_cover=sorted(cap.items()),
                relaxation_capacity=sum(cap.values()),
                upper=q['observed'] if mode=='joined' else q['required_entries'])


def fixtures():
    a,b,c=[(1,),(1,1),(2,)]
    opts=[frozenset(s) for s in [(a,),(b,),(c,),(a,b),(b,c)]]
    for panels in product(combinations(opts,2),repeat=2):
        stocks=[(1,2,[(s,1) for s in p]) for p in panels]
        floor,_=certificate(demands(stocks))
        oracle=min((Counter(choices[:2])|Counter(choices[2:])).total()
                   for choices in product(*sum(panels,())))
        assert floor<=oracle
    # 30 distinct items, all eight panels read through private permutations
    # and have a legal shared single-unit interpretation for each latent unit.
    items=[(i//6,i%6,6) for i in range(30)]
    panels=[]
    for k in range(8):
        key=lambda x:(x+k)%7
        rows=[tuple(map(key,reversed(w))) for w in reversed(items)]
        assert {tuple(reversed(tuple((v-k)%7 for v in w))) for w in rows}==set(items)
        panels.append((1,30,[(frozenset([profile(w),profile(w+(w[0],))]),1) for w in rows]))
    assert certificate(demands(panels))[0]<=30
    assert len(options('iin','AGREE','FSG',False))>=2
    return dict(exhaustive=100,private_maps=8,true_list=30)


if __name__=='__main__':
    data=dict(fixtures=fixtures(),rows={})
    for w,kind in product(('AGREE','IT','ZL'),('STA','GC','FSG','whole-table union','mixed relaxation')):
        rows=[calculate(w,m,kind) for m in ('single','joined')]
        for row in rows:
            row['envelope_floor']=max(30,rows[0]['profile_floor'],row['profile_floor'],row['clear_panel_floor'])
        data['rows'][w+'/'+kind]=rows
        print(w,kind,[(r['profile_floor'],r['envelope_floor'],r['wildcard_stock']) for r in rows],flush=True)
    Path('results/preparation/zodiac_compound_floors.json').write_text(json.dumps(data,separators=(',',':'))+'\n')

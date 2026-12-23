"""Width-only census. Pass a bound across missing observations, never a cleared donor slot."""
from collections import Counter, defaultdict, deque
from itertools import product
import json
from pathlib import Path
from tools.wheel_window_tail_census import released_lengths, reserved, snapshot, connection, SKELETON, FILTER


def fixtures():
    # Full state exploration for a three-slot toy, with every initial stock.
    # Fresh singleton 0, two seed singletons, short/long nonsingleton.
    for start in product(range(5),repeat=3):
        active={start}
        external=set(start)&{1,2}
        for _ in range(4):
            nxt=set()
            for state in active:
                for word in {0,3,4,*state}:
                    nxt.add((*state[1:],word))
                if 4 in state: nxt.add((*state[1:],3))  # delete from length three
            assert all((set(s)&{1,2})<=external for s in nxt)
            active=nxt
        assert len(external)<=sum(x<3 for x in start)
    # A pasted seed violates the no-reappearance premise; a Clear alone cannot.
    assert 1 not in {0,3,4} and 1 in (3,3,1)
    # All shapes of the actual last-eight queue. Give each seeded singleton
    # a different identity. Zero stands for any nonsingleton and -1 for a
    # legal fresh singleton. Editing any editable donor still gives zero here.
    for flags in product((False,True),repeat=8):
        queue=tuple(i+1 if bit else 0 for i,bit in enumerate(flags))
        survivors={v for v in queue if v>0}
        assert len(survivors)==sum(flags)
        for output in {-1,0,*queue}:
            following=(*queue[1:],output)
            assert {v for v in following if v>0}<=survivors
        # Copy the oldest donor cyclically: the bound is attainable for
        # every h, however long subsequent observation gaps last.
        replay=queue
        for _ in range(32):replay=(*replay[1:],replay[0])
        assert replay==queue


def geometry():
    excluded=reserved()
    with connection() as db:
        roster=[r for r in snapshot(db) if r[3] not in excluded]
        allowed={(w,r[3]) for r in roster for w in r[-1]}
        archived=released_lengths(allowed)
        pages=defaultdict(list)
        for group,split,page,loc,sheet,_,_,protected,sources in roster:
            by=[(w if w in sources else '',group,split,page,loc) for w in ('IT','ZL')]
            sub="SELECT "+SKELETON+" s,json_extract(record_json,'$.boundaries') b FROM loci WHERE "+FILTER
            sql="WITH a AS ("+sub+"),z AS ("+sub+") SELECT narrow_plan((SELECT s FROM a),(SELECT b FROM a),(SELECT s FROM z),(SELECT b FROM z),?)"
            n,m,ix,jx,_=json.loads(db.execute(sql,(*by[0],*by[1],int(protected))).fetchone()[0])
            for w,arg,size,indices in zip(('IT','ZL'),by,(n,m),(ix,jx)):
                if not size:continue
                old=archived.get((w,loc))
                safe=dict(db.execute("SELECT idx.value,length(json_extract(record_json,'$.segments['||idx.value||']')) FROM loci,json_each(?) idx WHERE "+FILTER,(json.dumps(indices),*arg)))
                if old is not None:
                    assert len(old)==size and all(old[i]==v for i,v in safe.items())
                pages[w,page].append((int(loc.rsplit('.',1)[1]),sheet,[safe.get(i) for i in range(size)],old is not None))
    return pages


def summarize(pages,archive_only):
    result={}
    for w in ('IT','ZL'):
        roster=[]; support=Counter(); filters=Counter(); window_counts=Counter()
        qt=[]; eligible_line_windows=Counter()
        for (v,page),lines in sorted(pages.items()):
            if v!=w:continue
            recent=deque([None]*8,maxlen=8)
            best=8; previous=-99; previous_strict=False; best_q=8
            for number,sheet,widths,strict in sorted(lines):
                if archive_only and not strict:continue
                if number!=previous+1 or not (previous_strict and strict):recent=deque([None]*8,maxlen=8)
                line=deque([None]*8,maxlen=8); line_best=8
                for rank,value in enumerate(widths):
                    if page=='f22v' and (number,rank)<(8,0):
                        qt.append(best_q)
                    if value==1:
                        roster.append([page,number,rank,sheet,best,line_best])
                        support[best]+=1;filters[line_best]+=1
                    # On non-strict rows the masked span can stand for
                    # multiple unknown units; no evidence crosses it.
                    if value is None and not strict:
                        recent=deque([None]*8,maxlen=8);line=deque([None]*8,maxlen=8)
                    else:
                        recent.append(value);line.append(value)
                    h=sum(x in (1,None) for x in recent);lh=sum(x in (1,None) for x in line)
                    best=min(best,h);line_best=min(line_best,lh)
                    window_counts[h]+=1;eligible_line_windows[lh]+=1
                    if page=='f22v' and number<8:
                        best_q=min(best_q,sum(x is None or x>=4 for x in recent))
                        qt.append(best_q)
                previous=number;previous_strict=strict
        # Each page contributes at most its largest suffix count minus h
        # to the number of distinct labels that could demand fresh slots.
        demand={}
        for page in sorted({x[0] for x in roster}):
            group=[x for x in roster if x[0]==page]
            demand[page]=max([0]+[len(group)-i-x[4] for i,x in enumerate(group)])
        result[w]=dict(best_h=dict(sorted(support.items())),line_h=dict(sorted(filters.items())),
                       window_end_h=dict(sorted(window_counts.items())),line_window_end_h=dict(sorted(eligible_line_windows.items())),
                       page_demand_ceiling=demand,distinct_fresh_ceiling=min(9,sum(demand.values())) if archive_only else sum(demand.values()),
                       earliest_qtch_possible_carriers=min(qt,default=None),singleton_sites=roster)
    return result


if __name__=='__main__':
    fixtures()
    pages=geometry()
    both={name:summarize(pages,flag) for name,flag in [('E180',True),('development',False)]}
    Path('results/preparation/wheel_page_survival.json').write_text(json.dumps(both,indent=2)+'\n')
    for name,rows in both.items():
        for w,r in rows.items():print(name,w,r['best_h'],r['line_h'],r['distinct_fresh_ceiling'],r['earliest_qtch_possible_carriers'])

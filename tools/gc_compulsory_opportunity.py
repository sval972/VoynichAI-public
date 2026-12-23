"""Census only. The SQL projection erases every GC separator before export."""
import json
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

from tools.reader_vote_address import CROSS, connection
from tools.released_equal_lines import lines
from tools.three_stock_bounds import COMPOUNDS

OUT = Path('results/preparation/gc_compulsory_opportunity.json')
UNPACK = {v:k for k,v in COMPOUNDS.items()}


def projection(signs):
    if any(c not in CROSS for c in signs):
        return None
    rendered = [CROSS[c] for c in signs]
    return ''.join(rendered), set(accumulate(map(len, rendered)))


def census():
    pages = {p:(f'{q}.{s}',g,part) for q,s,g,p,part in
             json.loads(Path('results/E2389/frame.json').read_bytes())['pages']}
    panels = json.loads(Path('results/E2392/boundary_ambiguity.json').read_bytes())['lines']
    status = Counter()
    status_sheets = defaultdict(set)
    counts = defaultdict(Counter)
    pools = defaultdict(lambda: defaultdict(list))
    with connection() as db:
        for key,views in lines():
            page,locus = key.split('/')
            sheet,group,part = pages[page]
            rows = db.execute("""SELECT replace(replace(replace(replace(
                json_extract(record_json,'$.text_without_comments'),'.',''),',',''),' ',''),char(9),'')
                FROM loci WHERE source_id='GC' AND folio_group=? AND split=? AND page=? AND locus_id=?
                AND locus_type IN ('P0','P1')""",(group,part,page,locus)).fetchall()
            result = projection(rows[0][0]) if len(rows)==1 and rows[0][0] else None
            reason = ('unavailable_or_nonunique' if len(rows)!=1 else 'unmapped_or_unreadable'
                      if result is None else 'different_stream' if result[0]!=''.join(views['raw'])
                      else 'aligned')
            status[reason] += 1
            status_sheets[reason].add(sheet)
            for unit,words in views.items():
                end = list(accumulate(map(len,words)))
                existing = set(end[:-1])
                cuts = panels[unit][key]
                target = set(cuts['always']) - existing
                counts[unit]['original'] += len(target)
                if reason!='aligned':
                    continue
                counts[unit]['aligned'] += len(target)
                stream = ''.join(words)
                literal_offsets = list(accumulate(len(UNPACK.get(c,c)) for c in stream))
                assert literal_offsets[-1]==len(result[0])
                for i in range(1,len(stream)):
                    if literal_offsets[i-1] not in result[1]:
                        continue
                    if i in existing:
                        counts[unit]['known_breaks'] += 1
                        continue
                    role = 'target' if i in target else 'foil' if i in cuts['never'] else 'optional'
                    counts[unit][role] += 1
                    if role=='optional':
                        continue
                    j = next(j for j,e in enumerate(end) if e>i)
                    start = end[j-1] if j else 0
                    pools[unit][role].append((sheet,stream[i-1:i+1],key,i,i-start,end[j]-i))
    out = {}
    for unit,pool in pools.items():
        used = set()
        matches = []
        for s,p,k,i,left,right in sorted(pool['target']):
            foils = [r for r in pool['foil'] if r[:2]==(s,p) and r[2:4] not in used]
            if not foils:
                continue
            f = min(foils,key=lambda r:(r[2]!=k, abs(r[4]-left)+abs(r[5]-right),
                                        abs(r[3]-i) if r[2]==k else 0,r[2],r[3]))
            used.add(f[2:4])
            matches.append([s,k,i,f[2],f[3]])
        targets=Counter(r[:2] for r in pool['target'])
        foils_by_context=Counter(r[:2] for r in pool['foil'])
        assert len(matches)==sum((targets & foils_by_context).values())
        matched = {(k,i) for _,k,i,_,_ in matches}
        fallback = []
        for s,p,k,i,left,right in sorted(pool['target']):
            if (k,i) in matched:
                continue
            foils = [r for r in pool['foil'] if r[0]==s and r[2:4] not in used]
            if foils:
                f = min(foils,key=lambda r:(r[2]!=k,abs(r[4]-left)+abs(r[5]-right),r[2],r[3]))
                used.add(f[2:4])
                fallback.append([s,k,i,f[2],f[3]])
        out[unit] = dict(counts=counts[unit],pairs=matches,by_sheet=Counter(r[0] for r in matches),
                         unmatched_context_pairs=fallback)
    return dict(line_status=status,sheets_by_status={k:len(v) for k,v in status_sheets.items()},
                roster_sheets=len(set.union(*status_sheets.values())),panels=out)


if __name__=='__main__':
    assert projection('m1')==('iinch',{3,5}) and projection('?') is None
    data=census()
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print(data['line_status'])
    for u,p in data['panels'].items():
        print(u,p['counts'],len(p['pairs']),len(p['by_sheet']),p['by_sheet'])

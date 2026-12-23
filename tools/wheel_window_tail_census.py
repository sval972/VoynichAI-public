"""Two outcome-free intakes. No singleton names or paired prefix/tail identities are exported."""
from collections import Counter,defaultdict
from hashlib import blake2b
from itertools import product,permutations
import gzip,json,re,secrets
from pathlib import Path
from tools.multiset_forecast_frame import snapshot
from tools.narrow_space_projection import SKELETON,FILTER
from tools.shifted_break_opportunity import reserved
from tools.soft_space_opportunity import connection,read

ROOT=Path('results/preparation')
def width_runs(tokens):
    for i,w in enumerate(tokens):
        if w!=1:continue
        prev=tokens[max(0,i-8):i]
        if len(prev)!=8 or None in prev:yield i,'history_unobserved'
        elif 1 in prev:yield i,'another_singleton'
        else:yield i,'forced'


def released_lengths(allowed):
    rows=defaultdict(dict)
    for w in ('IT','ZL'):
        p=Path(f'results/E180/v1/{w}_strict-v1/token_predictions.jsonl.gz')
        with gzip.open(p,'rb') as f:
            for line in f:
                loc=re.search(rb'"locus_id"\s*:\s*"([^"]+)"',line)[1].decode()
                if (w,loc) not in allowed:continue
                i=int(re.search(rb'"token_index"\s*:\s*(\d+)',line)[1])
                assert i not in rows[w,loc]
                rows[w,loc][i]=int(re.search(rb'"length"\s*:\s*(\d+)',line)[1])
    return rows


def intake():
    excluded=reserved()
    alloc=read('results/E2402/allocation.json')
    held={r[1] for v in alloc.values() for r in v['panel']}
    fit={r[1] for v in alloc.values() for r in v['training']}
    assert len(held)==22 and len(fit)==22 and not (fit&held)
    salt=secrets.token_bytes(32)
    def label(s):return blake2b(s.encode(),key=salt,digest_size=20).hexdigest()
    counts=defaultdict(Counter);windows=defaultdict(list)
    banks=[defaultdict(Counter) for _ in range(2)]
    with connection() as db:
        roster=[r for r in snapshot(db) if r[3] not in excluded]
        allowed={(w,r[3]) for r in roster for w in r[-1]}
        old=released_lengths(allowed)
        db.create_function('anon',1,label)
        for g,sp,page,loc,sheet,hand,section,protected,sources in roster:
            args=[(w if w in sources else '',g,sp,page,loc) for w in ('IT','ZL')]
            q="SELECT "+SKELETON+" s,json_extract(record_json,'$.boundaries') b FROM loci WHERE "+FILTER
            sql="WITH a AS ("+q+"), z AS ("+q+") SELECT narrow_plan((SELECT s FROM a),(SELECT b FROM a),(SELECT s FROM z),(SELECT b FROM z),?)"
            n,m,ix,jx,_=json.loads(db.execute(sql,(*args[0],*args[1],int(protected))).fetchone()[0])
            for w,size,indices,arg in zip(('IT','ZL'),(n,m),(ix,jx),args):
                if not indices:continue
                oldrow=old.get((w,loc))
                if oldrow is not None:
                    assert set(oldrow)==set(range(size)), 'archived rank geometry disagrees'
                    widths=[None]*size
                    for i in indices:widths[i]=oldrow[i]
                    counts[w]['archived_lines']+=1
                    counts[w]['known_slots']+=len(indices)
                    for i,kind in width_runs(widths):
                        counts[w][kind]+=1
                        if kind=='forced':windows[w].append([sheet,loc,i])
                if section is None or sheet not in held|fit:continue
                # Margins use disjoint queries. The unexported common context
                # is only the three-sign suffix, length and a geometry role.
                sub="""SELECT idx.value i,json_extract(record_json,'$.segments['||idx.value||']') word
                       FROM loci,json_each(?) idx WHERE """+FILTER
                for k,fragment in enumerate(('substr(word,1,4)','substr(word,5)')):
                    sql="WITH words AS ("+sub+") SELECT (2*i>=?),length(word),anon(substr(word,2,3)),anon("+fragment+"),count(*) FROM words WHERE length(word) BETWEEN 6 AND 29 GROUP BY 1,2,3,4"
                    for role,length,ctx,part,count in db.execute(sql,(json.dumps(indices),*arg,size)):
                        banks[k][w,sheet,(section,role,length,ctx)][part]+=count
    assert set(banks[0])==set(banks[1])
    school=[defaultdict(Counter) for _ in range(2)]
    for key,l in banks[0].items():
        w,s,c=key
        assert l.total()==banks[1][key].total()
        if s in fit:
            for k in range(2):school[k][w,c].update(banks[k][key])
    tail={}
    for w in ('IT','ZL'):
        sides=Counter();sheets=defaultdict(set);margins=[]
        for key,l in banks[0].items():
            v,s,c=key;r=banks[1][key]
            if v!=w:continue
            sides['words']+=l.total()
            if min(len(l),len(r))<2:continue
            arm='fit' if s in fit else 'held'
            sides[arm+'_cells']+=1;sides[arm+'_tokens']+=l.total();sheets[arm].add(s)
            if arm=='fit':continue
            common=[set(b)&set(school[k][w,c]) for k,b in enumerate((l,r))]
            n=min(map(len,common))
            for name,ok in [('any_training',n>=1),('two_each',n>=2)]:
                if ok:
                    sides[name+'_cells']+=1;sides[name+'_tokens']+=l.total();sheets[name].add(s)
            margins.append(dict(left=sorted(l.values()),right=sorted(r.values()),training_overlap=list(map(len,common))))
        tail[w]=dict(counts=sides,distinct_sheets={k:len(v) for k,v in sheets.items()},
                     held_margins=sorted(margins,key=lambda a:json.dumps(a,sort_keys=True)))
    return dict(window={w:dict(counts=counts[w],forced_sites=windows[w],forced_sheets=len({r[0] for r in windows[w]})) for w in ('IT','ZL')},tail=tail)


def fixtures():
    assert list(width_runs([2]*8+[1]))==[(8,'forced')]
    assert list(width_runs([2]*7+[None,1]))==[(8,'history_unobserved')]
    assert list(width_runs([1]+[2]*7+[1]))[-1]==(8,'another_singleton')
    for freq in product(range(1,4),repeat=5):
        for cap in (3,4):
            best=max(sum(freq[i] for i in choice) for choice in permutations(range(5),cap))
            assert sum(freq)-best==sum(sorted(freq)[:-cap])
    for n in range(1,14):
        # Maximize the unavoidable mass over all ways the anonymous observations
        # could occupy up to four types. Balanced sizes attain the ceiling.
        for cap in (1,2,3):
            best=max(n-sum(sorted(f,reverse=True)[:cap]) for f in product(range(n+1),repeat=4) if sum(f)==n)
            q,r=divmod(n,4)
            assert best==n-(cap*q+min(cap,r))


if __name__=='__main__':
    fixtures()
    result=intake()
    (ROOT/'wheel_window_tail_census.json').write_text(json.dumps(result,indent=2)+'\n')
    for w in ('IT','ZL'):print(w,result['window'][w]['counts'],result['tail'][w]['counts'],result['tail'][w]['distinct_sheets'])

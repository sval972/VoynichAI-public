"""In-memory producer on a single prevalidated reading and scope. PRIVATE output."""
from collections import Counter,defaultdict
from functools import lru_cache
from producer import inspect, classify, rank_value

LIMITS = (20,22,24)


def compact(z):
    # Presence of a nonliteral used book is a separate question from its size.
    n,b=z['n'],z['budget']
    return (n,z['rank'],z['lower'],z['upper'],z['state'],b-n,
            *(classify(z,k) for k in (*LIMITS,b-1)))


def hist(rows):
    counts = Counter(rows)
    return [list(k)+[v] for k,v in sorted(counts.items())]


def compute(items):
    """items = tuple of (sheet, word) in fixed occurrence order. No sorting by score."""
    if not items:
        raise ValueError('empty requested scope')
    @lru_cache(maxsize=96)
    def cached_rank(vectors,dimension):
        return rank_value(vectors,dimension)
    book = Counter(w for _,w in items)
    budget = len(set(''.join(book)))
    def certify(stock):
        return inspect(stock,budget,cached_rank)
    full = certify(book)
    summary = dict(full=list(compact(full)),words=len(items),
                   forced=dict(Counter(p['reason'] or 'open' for p in full['proof'].values())),
                   saturated=sum(p['r0']==budget-1 for p in full['proof'].values()),
                   all_saturated=full['powers'] is not None)
    yield ('full',full)
    # A retained subset proves the same interval for many individual deletions.
    # If it cannot, split the block, eventually testing individual omissions.
    assignments={} if not full['witness'] else dict(zip(sorted(book),full['witness'][1],strict=True))
    def certify_block(omit):
        if (full['state']=='unresolved' or full['upper']!=full['lower'] or len(omit)<3):
            return None
        retained = set(book)-set(omit)
        if assignments and not any(len(u)>1 for w in retained for u in assignments[w]):
            return None
        part=certify(retained)
        if part['n']!=budget or part['rank']!=full['rank'] or part['lower']!=full['upper']:
            return None
        if full['state']=='literal' and part['state']!='literal':
            return None
        return part
    entries=[compact(full)]*sum(v for v in book.values() if v>1)
    def visit(omit):
        part=certify_block(omit)
        if part:
            yield (('block',tuple(omit)),part)
            entries.extend([compact(full)]*len(omit))
        elif len(omit)>=6 and full['state']!='unresolved' and full['lower']==full['upper']:
            yield from visit(omit[::2])
            yield from visit(omit[1::2])
        else:
            for word in omit:
                z=certify(book.keys()-{word})
                entries.append(compact(z))
                yield (('word',word),z)
    unique=[w for w in sorted(book) if book[w]==1]
    yield from visit(unique[::2])
    yield from visit(unique[1::2])
    summary['word']=hist(entries)
    sheets = defaultdict(Counter)
    for h,w in items:
        sheets[h][w]+=1
    entries = []
    for h in sorted(sheets):
        z=certify(book-sheets[h])
        entries.append(compact(z))
        yield (('sheet',h),z)
    summary['sheet']=hist(entries)
    cached_rank.cache_clear()
    yield ('summary',summary)

"""Trace literal runs through already validated reversible unit spans."""

from itertools import groupby


def trace(start,count,spans,audit=False):
    end = start+count
    if audit:
        owner = {j:i for i,s in enumerate(spans) for j in range(s['start'],s['end'])}
        ids = sorted({owner[j] for j in range(start,end)})
    else:
        ids = [i for i,s in enumerate(spans) if start<s['end'] and s['start']<end]
    selected = [spans[i] for i in ids]
    assert selected and selected[0]['start']<=start<end<=selected[-1]['end']
    before,after = selected[0]['start']<start,selected[-1]['end']>end
    codes = [s['code'] for s in selected]
    if before or after:
        status = 'CROSSES_BOTH' if before and after else 'CROSSES_START' if before else 'CROSSES_END'
    elif len(selected)<count:
        status = 'PURE_GROUPING'
    elif len(set(codes))==1:
        status = 'ONE_TO_ONE'
    else:
        status = 'DISTINCT_CODES'
    return dict(status=status,span_indices=ids,codes=codes,
                boundaries=[[s['start'],s['end']] for s in selected])


def singleton_runs(codes,aliases,audit=False):
    if audit:
        chunks,i = [],0
        while i<len(codes):
            j = i+1
            while j<len(codes) and codes[j]==codes[i]:
                j += 1
            chunks.append((codes[i],i,j-i))
            i = j
    else:
        chunks,i = [],0
        for code,group in groupby(codes):
            n = sum(1 for _ in group)
            chunks.append((code,i,n))
            i += n
    return [(next(iter(aliases[c])),i,n) for c,i,n in chunks
            if aliases[c] in ({'i'},{'e'})]

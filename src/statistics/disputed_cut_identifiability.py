"""Exact local boundary identifiability for a fixed word acceptor."""

from itertools import accumulate


def extract(inserted,omitted,audit=False):
    assert ''.join(inserted)==''.join(omitted)
    masks = [set(accumulate(map(len,words))) for words in (inserted,omitted)]
    extra, = masks[0]-masks[1]
    assert masks[1]<=masks[0] and all(words and all(words) for words in (inserted,omitted))
    stream = ''.join(omitted)
    if audit:
        for k,word in enumerate(omitted):
            start = sum(map(len,omitted[:k]))
            if start<extra<start+len(word):
                return start,start+len(word),extra,word
        raise AssertionError('no containing omitted interval')
    boundaries = masks[1] | {0}
    left = max(x for x in boundaries if x<extra)
    right = min(x for x in boundaries if x>extra)
    return left,right,extra,stream[left:right]


def legal_offsets(text,accept,audit=False):
    assert len(text)>=2
    if audit:
        return [offset for offset in range(len(text))
                if all(accept(w) for w in ((text,) if offset==0 else (text[:offset],text[offset:])))]
    cuts = [0] if accept(text) else []
    for i in range(1,len(text)):
        if accept(text[:i]) and accept(text[i:]):
            cuts.append(i)
    return cuts


def classify(legal,recorded):
    selected = sorted({0,recorded}.intersection(legal))
    if len(legal)==1 and selected:
        disposition = 'UNIQUE_RECORDED'
    elif not legal:
        disposition = 'NO_LEGAL_MASK'
    elif not selected:
        disposition = 'OTHER_ONLY'
    elif len(selected)==2:
        disposition = 'BOTH_RECORDED_LEGAL'
    else:
        disposition = 'ONE_RECORDED_AND_OTHER_LEGAL'
    return dict(disposition=disposition,legal_offsets=legal,recorded_legal_offsets=selected,
                identifies_recorded=disposition=='UNIQUE_RECORDED')

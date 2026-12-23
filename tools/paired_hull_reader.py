"""Paired training and queries only on opaque spellings."""
from common_hull import paired,check


def transduce(word, mapping):
    # Suffix DP over all admissible cuts. All paths on a valid offer agree.
    result={len(word):''}
    for i in reversed(range(len(word))):
        choices={mapping[word[i:j]]+result[j] for j in result if j>i and word[i:j] in mapping}
        if len(choices)>1:
            raise ValueError('inconsistent derivation')
        if choices:
            result[i]=choices.pop()
    return result.get(0)


def learn(left,right):
    evidence=paired(left,right)
    if not check(left,right,evidence):
        return None
    a,b=evidence['books']
    return dict(zip(a,b,strict=True)),dict(zip(left,right,strict=True))


def predict(offer):
    left,right,questions=offer
    learned=learn(left,right)
    calls=[]
    for queries in questions:
        book=[]
        for word in queries:
            if learned is None:
                row=[None,None]
            else:
                row=[transduce(word, table) for table in learned]
                if row[1] is not None and row[1]!=row[0]:
                    raise ValueError('loss')
            book.append(row)
        calls.append(book)
    return [learned is not None,calls]

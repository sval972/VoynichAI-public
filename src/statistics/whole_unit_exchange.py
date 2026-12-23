"""Determine whether a literal edit is exactly an exchange of two grouped units."""


def pure(word, original, alternative, audit=False):
    if original is None or alternative is None:
        return False
    units,spans = original
    swapped,other_spans = alternative
    i,j = 1,len(word)-2
    positions = [(s['start'],s['end']) for s in spans]
    if positions!=[(s['start'],s['end']) for s in other_spans]:
        return False
    index = {p:k for k,p in enumerate(positions)}
    left,right = index.get((i,i+1)),index.get((j,j+1))
    if left is None or right is None or units[left]==units[right]:
        return False
    if audit:
        return all(code==units[right if k==left else left if k==right else k] for k,code in enumerate(swapped))
    expected = list(units)
    expected[left],expected[right] = expected[right],expected[left]
    return list(swapped)==expected

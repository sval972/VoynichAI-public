"""Ordered common-source existence for two finite lists. No IO or sample loader."""
from collections import deque, defaultdict
from free_hull_invented import certificate
from free_hull_verify import require, verify, uniquely_decodable


def canonical(paths):
    indices = {}
    return tuple(tuple(indices.setdefault(token, len(indices)) for token in row)
                 for row in paths), tuple(indices)


def paired(left, right):
    """Sample lists of matched nonempty strings. Output the coarsest alignment or a refutation."""
    require(left and len(left) == len(right))
    p, q = certificate(left), certificate(right)
    x, a = canonical(p['paths'])
    y, b = canonical(q['paths'])
    if x == y:
        return {'source': x, 'books': (a,b), 'proofs': (p,q)}
    return {'proofs': (p,q)}


def check(left, right, evidence):
    """Independently verify both free hull certificates. Compare paths by a partial bijection."""
    require(left and len(left) == len(right))
    p,q = evidence['proofs']
    verify(left,p)
    verify(right,q)
    links, inverse = {}, {}
    clash = False
    for a,b in zip(p['paths'], q['paths'], strict=True):
        if len(a) != len(b):
            clash = True
            break
        for u,v in zip(a,b):
            if links.setdefault(u,v) != v or inverse.setdefault(v,u) != u:
                clash = True
                break
    if clash:
        require(set(evidence)=={'proofs'})
        return False
    require(set(evidence)=={'proofs','source','books'})
    source = evidence['source']
    size = len(links)
    require(len(source)==len(left) and len(evidence['books'])==2)
    used = set()
    for row in source:
        require(row)
        for j in row:
            require(type(j) is int and 0 <= j <= len(used))
            used.add(j)
    require(len(used)==size)
    for sample,book,proof in zip((left,right),evidence['books'],(p,q)):
        require(len(book)==size and set(book)==set(proof['basis']) and uniquely_decodable(book))
        for w,row,path in zip(sample,source,proof['paths'],strict=True):
            require(tuple(book[i] for i in row)==tuple(path))
            require(''.join(book[i] for i in row)==w)
    return True


def message(words, seq):
    return ''.join(words[i] for i in seq)


def walks(words):
    """Paths from the empty residual to itself are precisely pairs of equal messages.
    Zero means left longer, one right longer. Root always emits left first."""
    root = (0, '')
    first = {root: ()}
    back = defaultdict(list)
    todo = deque([root])
    while todo:
        u = todo.popleft()
        side, tail = u
        grow = (1 - side) if tail else 0
        for i,w in enumerate(words):
            if w == tail:
                v = root
            elif w.startswith(tail):
                v = grow, w[len(tail):]
            elif tail.startswith(w):
                v = side, tail[len(w):]
            else:
                continue
            event = (grow,i)
            back[v].append((u,event))
            if v not in first:
                todo.append(v)
                first[v] = first[u]+(event,)
    last = {root: ()}
    todo.append(root)
    while todo:
        v = todo.popleft()
        for u,e in back[v]:
            if u not in last:
                todo.append(u)
                last[u] = (e,) + last[v]
    for v, end in last.items():
        for u,e in back[v]:
            path = first[u] + (e,) + end
            yield (tuple(i for side,i in path if side==0),
                   tuple(i for side,i in path if side==1))


def shortest(left, right):
    """Minimize total number of supplied word occurrences in a separating equality.
    Return None if kernels coincide, not necessarily if the hull tests agree."""
    require(left and len(left)==len(right) and all(type(w) is str and w for w in (*left,*right)))
    best = None
    for x,y in ((left,right),(right,left)):
        for a,b in walks(x):
            require(message(x,a)==message(x,b))
            if message(y,a)!=message(y,b):
                item = (len(a)+len(b), *sorted((a,b)))
                if best is None or item < best:
                    best = item
    return best

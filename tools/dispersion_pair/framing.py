"""Generic framing only, from the inspected group reader. No previous endpoints."""
import json
import re
def require(ok):
    if not ok:
        raise ValueError

SPLIT = {"train":47, "validation":28, "test":26}
# Pinned Python writers use ordinary ASCII structural keys on traversed paths.
SPACE = re.compile(rb'[ \t\r\n]*+')
QUOTE = re.compile(rb'"(?:[^"\\\x00-\x1f]++|\\.)*+"')
SCALAR = re.compile(rb'(?:null|true|false|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)')
STOP = re.compile(rb'["{}\[\]]')
END = {123:125,91:93}


def skip(data, start):
    """Locate the end of a value. Never materialize descendants of an opaque sibling."""
    first = data[start]
    if first not in END:
        return (QUOTE if first == 34 else SCALAR).match(data,start).end()
    stack = [END[first]]
    i = start+1
    while stack:
        j = STOP.search(data,i).start()
        token = data[j]
        if token == 34:
            i = QUOTE.match(data,j).end()
            continue
        if token in END:
            stack.append(END[token])
            require(len(stack) <= 64)
        else:
            require(token == stack.pop())
        i = j+1
    return i


def root(data):
    i = SPACE.match(data).end()
    end = skip(data,i)
    require(SPACE.match(data,end).end() == len(data))
    return i,end


def fields(data, span, array=False):
    # Names and spans only on selected envelopes. No JSON decoding of leaves elsewhere.
    lo,hi = span
    start = 91 if array else 123
    require(data[lo] == start and data[hi-1] == END[start])
    out = {}
    i = SPACE.match(data,lo+1).end()
    if i == hi-1:
        return out
    while True:
        require(len(out) < 128)
        key = len(out)
        if not array:
            j = QUOTE.match(data,i).end()
            key = data[i+1:j-1]
            require(re.fullmatch(rb'[A-Za-z0-9_]+',key) and key not in out)
            i = SPACE.match(data,j).end()
            require(data[i] == 58)
            i = SPACE.match(data,i+1).end()
        j = skip(data,i)
        out[key] = i,j
        i = SPACE.match(data,j).end()
        if i == hi-1:
            return out
        require(i < hi-1 and data[i] == 44)
        i = SPACE.match(data,i+1).end()


def leaf(data, span):
    i,j = span
    require(j-i <= 2048 and data[i] not in END)
    return json.loads(data[i:j])


def train(data, sizes, deny):
    split = fields(data,root(data))
    require(len(split) == sum(sizes.values()))
    counts = dict.fromkeys(sizes,0)
    allowed = set()
    for g,node in split.items():
        label = leaf(data,fields(data,node)[b'split'])
        counts[label] += 1
        if label == "train":
            require(g not in deny)
            allowed.add(g)
    require(counts == sizes)
    return allowed

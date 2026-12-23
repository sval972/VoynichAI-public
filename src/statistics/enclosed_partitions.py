"""Find actually repeated enclosed strings with incompatible internal word boundaries."""
from collections import defaultdict
from itertools import accumulate, combinations


def fragments(spans, combined, audit):
    index = defaultdict(lambda: defaultdict(set))
    for location, words in sorted(spans.items()):
        # An admitted common span stores three exact renderings for each sign.
        rendered = [tuple("".join(chars) for chars in zip(*word)) if combined else (word,)
                    for word in words]
        for start in range(len(rendered)):
            for stop in range(start+1, min(start+4, len(rendered))+1):
                parts = list(zip(*rendered[start:stop]))
                key = tuple("".join(ws) for ws in parts)
                if not all(4 <= len(text) <= 24 for text in key):
                    continue
                cuts = tuple(tuple(accumulate(map(len, ws[:-1]))) for ws in parts)
                if audit:
                    for text, mask, ws in zip(key, cuts, parts):
                        bounds = (0, *mask, len(text))
                        assert tuple(text[a:b] for a,b in zip(bounds, bounds[1:])) == ws
                offset = location[-1]
                index[key][cuts].add((*location[:3], offset+start, offset+stop))
    return index


def representatives(a, b, same_group):
    # At most two distinct lines from one side are needed to witness different lines.
    if same_group:
        left, right = defaultdict(list), defaultdict(list)
        for x in sorted(a):
            left[x[0]].append(x)
        for y in sorted(b):
            right[y[0]].append(y)
        pools = [(left[g], right[g]) for g in sorted(left.keys() & right.keys())]
    else:
        pools = [(sorted(a), sorted(b))]
    for xs, ys in pools:
        first = xs[0]
        second = next((x for x in xs if x[:3] != first[:3]), None)
        for x in (first, second):
            if x is not None:
                y = next((y for y in ys if y[:3] != x[:3]), None)
                if y is not None:
                    yield x, y
                    break


def evaluate(index, known_count, audit):
    collisions = []
    same_groups = set()
    repeat_keys = keys = events = 0
    for text, variants in sorted(index.items()):
        bins = defaultdict(dict)
        for masks, occurrences in variants.items():
            counts = {len(mask)+1 for mask in masks}
            assert len(counts) == 1
            bins[next(iter(counts)) if known_count else 0][masks] = occurrences
        for count, choices in sorted(bins.items()):
            keys += 1
            sites = set.union(*choices.values())
            events += len(sites)
            repeat_keys += len({x[:3] for x in sites}) >= 2
            example = None
            private = {}
            for (ma, a), (mb, b) in combinations(sorted(choices.items()), 2):
                if not all(x != y for x,y in zip(ma, mb)):
                    continue
                if example is None:
                    pair = next(representatives(a, b, False), None)
                    if pair:
                        example = [*pair, ma, mb]
                for x,y in representatives(a, b, True):
                    private.setdefault(x[0], [x,y,ma,mb])
            if audit:
                # Independent existence test using sets of original physical lines.
                def distinct_lines(a, b):
                    return len({x[:3] for x in a | b}) > 1
                possible = any(distinct_lines(a, b) and all(i != j for i,j in zip(ma,mb))
                               for ma,a in choices.items() for mb,b in choices.items())
                assert possible == (example is not None)
            if example:
                collisions.append(dict(text=text,count=count,example=example,private=private))
                same_groups.update(private)
    return dict(keys=keys,occurrences=events,repeated=repeat_keys,ambiguous=len(collisions),
                private_keys=sum(bool(c["private"]) for c in collisions),private_groups=sorted(same_groups),
                examples=collisions)

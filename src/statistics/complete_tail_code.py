"""Finite exact parses of three parallel joined word representations."""

from collections import Counter, defaultdict


START = (0, 0, 0)


def role(start, end, final):
    return 'FIRST' if start == START else 'LAST' if end == final else 'BODY'


def graph(streams, inventory, eligible, audit, budget):
    final = tuple(map(len, streams))
    by_initial = defaultdict(list)
    for word in sorted(inventory):
        by_initial[word[0]].append(word)
    pending = {START}
    paths = {}
    while pending:
        pos = min(pending)
        pending.remove(pos)
        budget()
        i, j, k = pos
        choices = []
        if pos != final and all(p < n for p, n in zip(pos, final, strict=True)):
            if audit:
                words = (streams[0][i:end] for end in range(i + 1, final[0] + 1))
                words = (w for w in words if w in inventory)
            else:
                words = (w for w in by_initial[streams[0][i]] if streams[0].startswith(w, i))
            for w in words:
                left, right = inventory[w]
                nxt = i + len(w), j + len(left), k + len(right)
                if pos == START and nxt == final:
                    continue
                if streams[1][j:nxt[1]] != left or streams[2][k:nxt[2]] != right:
                    continue
                if eligible is not None and role(pos, nxt, final) not in eligible[w]:
                    continue
                choices.append((w, nxt))
                if nxt not in paths:
                    pending.add(nxt)
        paths[pos] = sorted(choices)
    paths.setdefault(final, [])
    return paths, final


def merge(target, count, n, examples):
    prior, known = target.get(count, (0, []))
    target[count] = prior + n, sorted(known + examples)[:2]


def summarize(paths, final, audit):
    origin, sink = (START, final) if audit else (final, START)
    frames = defaultdict(dict)
    frames[origin][0] = 1, [()]
    if audit:
        for pos in sorted(paths):
            for word, end in paths[pos]:
                for count, (n, examples) in frames[pos].items():
                    merge(frames[end], count+1, n, [(*ex, word) for ex in examples])
    else:
        for pos in sorted(paths, reverse=True):
            for word, end in paths[pos]:
                for count, (n, examples) in frames[end].items():
                    merge(frames[pos], count+1, n, [(word, *ex) for ex in examples])
    return frames[sink]


def recorded_states(words, inventory):
    positions = [START]
    for w in words:
        state = positions[-1]
        left, right = inventory[w]
        positions.append(tuple(i+n for i,n in zip(state,(len(w),len(left),len(right)),strict=True)))
    return positions


def accepts(paths, words, positions):
    return all((w, end) in paths.get(start, ()) for w, start, end in zip(
        words, positions[:-1], positions[1:], strict=True))


def local_only(paths, positions, audit):
    """Count parses factorizable into excursions over at most two recorded words."""
    anchors = {p: i for i, p in enumerate(positions)}
    if audit:
        partial = defaultdict(Counter)
        partial[START][0, 0] = 1
        for pos in sorted(paths):
            for _, nxt in paths[pos]:
                next_anchor = anchors.get(nxt)
                for (last, count), n in partial[pos].items():
                    if next_anchor is None or next_anchor - last <= 2:
                        partial[nxt][last if next_anchor is None else next_anchor, count + 1] += n
        return Counter({count: n for (_, count), n in partial[positions[-1]].items()})

    totals = [Counter({0: 1}), *(Counter() for _ in positions[1:])]
    states = sorted(paths)
    for i, start in enumerate(positions[:-1]):
        if not totals[i]:
            continue
        stop = positions[min(i+2, len(positions)-1)]
        run = defaultdict(Counter)
        run[start][0] = 1
        for pos in states:
            if pos < start or pos > stop:
                continue
            for _, nxt in paths.get(pos, ()):
                if nxt > stop:
                    continue
                for k, n in run[pos].items():
                    if nxt in anchors:
                        for used, ways in totals[i].items():
                            totals[anchors[nxt]][used+k+1] += ways*n
                    else:
                        run[nxt][k+1] += n
    return totals[-1]

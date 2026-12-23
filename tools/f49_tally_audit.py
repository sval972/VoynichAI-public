"""Independent phase search. Scan periods, propagating feasible positions and label assignments."""
from itertools import product
import re


def raw_band(source_line, locus):
    # A single physical record. Never silently discard continuation lines or unknown markup.
    parts = re.fullmatch(r"<f49v\.(\d+),[^>]*>\s*(.*)", source_line)
    if not parts or int(parts[1]) != locus:
        raise ValueError("Unexpected raw locus")
    body = re.sub(r"\s+", "", parts[2])
    if any(tag not in {"%", "$", "-", "~"} for tag in re.findall(r"<([^>]*)>", body)):
        raise ValueError("Unsupported inline markup")
    body = body.replace("<%>", "").replace("<$>", "")
    body = body.replace("<->", ",").replace("<~>", ",")
    if re.search(r"[<>]|\[[^\]]*[.,]|{[^}]*[.,]", body):
        raise ValueError("Unresolved internal separator")
    if not all(re.split(r"[.,]", body)):
        raise ValueError("Empty segment")
    return 1 + body.count("."), 1 + body.count(".") + body.count(",")


def phase_fits(labels, bands, *, exact=False):
    ids = {}
    for tag in labels:
        if tag is not None:
            ids.setdefault(tag, len(ids))
    ceiling = min(sum(hi for _, hi in bands[i:j])
                  for i, tag in enumerate(labels) if tag is not None
                  for j in range(i + 1, len(labels)) if labels[j] == tag)
    found = {}
    for period in range(len(ids), ceiling + 1):
        states = {(0, (-1,) * len(ids))}
        for i, tag in enumerate(labels):
            valid = set()
            for phase, mapping in states:
                if tag is not None:
                    k = ids[tag]
                    if mapping[k] == -1 and phase not in mapping:
                        mapping = mapping[:k] + (phase,) + mapping[k + 1:]
                    if mapping[k] != phase:
                        continue
                valid.add((phase, mapping))
            if not valid:
                break
            if i == len(bands):
                if exact:
                    if len(valid) != 1:
                        raise ValueError("Ambiguous exact result")
                    mapping = next(iter(valid))[1]
                    found[period] = {t: mapping[k] for t, k in ids.items()}
                else:
                    found[period] = True
            else:
                lo, hi = bands[i]
                states = {((phase + d) % period, mapping) for phase, mapping in valid
                          for d in range(hi if exact else lo, hi + 1)}
    return found


def audit(labels, bands):
    witnesses = ("IT", "ZL")
    exact = {w: phase_fits(labels, bands[w], exact=True) for w in witnesses}
    possible = {w: sorted(phase_fits(labels, bands[w])) for w in witnesses}
    common = sorted(set.intersection(*(set(s) for s in possible.values())))
    def agree(a, b):
        return {k: a[k] for k in a.keys() & b.keys() if a[k] == b[k]}
    same = agree(*exact.values())
    hits = total = 0
    for i, j, k in product(range(13), range(4), range(3)):
        fits = []
        for w in witnesses:
            rows = bands[w]
            shifted = rows[i:13]+rows[:i]+rows[13+j:17]+rows[13:13+j]+rows[17+k:]+rows[17:17+k]
            fits.append(phase_fits(labels, shifted, exact=True))
        hits += bool(agree(*fits))
        total += 1
    envelope = [(min(pair[0] for pair in row),max(pair[1] for pair in row))
                for row in zip(*(bands[w] for w in witnesses))]
    hull = sorted(phase_fits(labels,envelope))
    verdict = "clear_failure" if not hull else "support" if same and hits / total <= .05 else "inconclusive"
    return dict(verdict=verdict, possible=possible, common_possible=common, hull_possible=hull, maximal=exact,
                shared_maximal=same, rotation_hits=hits, rotations=total)

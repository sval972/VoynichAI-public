"""Order and near-relative measurements on complete lines with supplied coordinates."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import pairwise
import json
from math import log2
from statistics import mean

from src.corpus.atomic_units import UnitMap
from src.statistics.campaign_generators import ROOT
from src.statistics.campaign_panel import entropy
from src.statistics.page_edit_support import edit_distance
from tools import E1504_math
from tools.palette_near_core import count as palette_count


def mutual_information(cells):
    ends, starts = Counter(),Counter()
    for (end,start),n in cells.items():
        ends[end] += n
        starts[start] += n
    return entropy(ends)+entropy(starts)-entropy(cells)


@lru_cache(maxsize=1)
def palettes():
    return json.loads((ROOT/"results/E2242/producer_definitions.json").read_bytes())["palettes"]


@lru_cache(maxsize=2)
def unit_map(witness):
    filename = {"ZL":"STA-Eva_def.bit","IT":"STA-EvaT_def.bit"}[witness]
    return UnitMap.read(ROOT/"data/raw/E008_sources"/filename)


@lru_cache(maxsize=65536)
def sta_length(witness,word):
    try:
        return len(unit_map(witness).encode(word)[0])
    except ValueError:
        return None


def matched_current(words, witness):
    tail = words[1:]
    sizes = [sta_length(witness,w) for w in tail]
    if len(tail)<2 or None in sizes:
        return None
    states = [int(w.startswith("q"))+2*int(w.endswith("y")) for w in tail]
    row = {"states":states,"lengths":list(zip(map(len,tail),sizes))}
    flags = range(4)
    observed = E1504_math.parts(states,flags,False)[2]
    expected = E1504_math.expected(row,flags,False)[2]
    return float(observed-expected),len(states)-1


def fine_tables(words):
    """FREE whole-word reference from E713. Return E[counts] before computing MI."""
    n=len(words)
    real = Counter((a[-1],b[0]) for a,b in pairwise(words))
    expected = Counter()
    if n>=2:
        ends = Counter(w[-1] for w in words)
        starts = Counter(w[0] for w in words)
        same = Counter((w[-1],w[0]) for w in words)
        for a,na in ends.items():
            for b,nb in starts.items():
                expected[a,b] = (na*nb-same[a,b])/n
    return real, expected


@lru_cache(maxsize=65536)
def distance(a,b):
    return edit_distance(a,b)


def donor_cost(line,donor):
    return mean(min(distance(w,d) for d in donor) for w in line)


def order_features(rows,witness,by_group=False):
    palettes_for_view = palettes()[witness]
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(row)
    scores = defaultdict(list)
    contributions={}
    support = Counter()
    for group,records in groups.items():
        observed, expected = Counter(),Counter()
        typed = broad = pairs = current_den = 0
        residual = 0.
        donors = []
        lookup = {(r["page"],r["ordinal"]):r["words"] for r in records}
        for r in records:
            words = r["words"]
            n,t,b = palette_count(" ".join(words),palettes_for_view)
            pairs += n
            typed += t
            broad += b
            a,e = fine_tables(words)
            observed.update(a)
            expected.update(e)
            current = matched_current(words,witness)
            if current is not None:
                diff,den=current
                residual += diff
                current_den += den
            prev = lookup.get((r["page"],r["ordinal"]-1))
            other = lookup.get((r["page"],r["ordinal"]-2))
            if prev and other:
                donors.append(donor_cost(words,other)-donor_cost(words,prev))
        contributions[group]=values={
            20:(broad-typed)/pairs if pairs else None,21:mean(donors) if donors else None,
            23:mutual_information(observed)-mutual_information(expected) if observed else None,
            24:1000*residual/current_den if current_den else None}
        for k,value in values.items():
            if value is not None:
                scores[k].append(value)
        support.update(pair_opportunities=pairs,donor_line_triples=len(donors),
                       full_edges=observed.total(),current_edges=current_den)
    result={k:mean(scores[k]) if scores[k] else None for k in (20,21,23,24)},dict(support)
    return (*result,contributions) if by_group else result

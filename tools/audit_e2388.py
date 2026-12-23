"""Independent Book IV scientific replay. No draw, vault access or operator entry point.

The functions work on supplied, decoded objects. The accompanying tests use made-up
catalogs. Processing a real record requires prior authentication and truth release.
"""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import accumulate, combinations, product
from random import Random

import numpy as np


ALPHA = "abcdefghiklmnopqrstuxyz"
OUTPUT = {c: tuple(c + {"f": "s", "k": "b", "y": "i"}.get(c, "")) for c in ALPHA}
READ = {s: "".join(c for c in ALPHA if s in OUTPUT[c]) for s in ALPHA}
BITS = {c: 1 << i for i, c in enumerate(ALPHA)}


def fit(lines, tables):
    """Replay the 16 deterministic restarts, using direct gram-score table indices."""
    n = len(ALPHA)
    frequency = Counter(ch for line in lines for ch in line if ch is not None)
    seen = sorted(sorted(frequency, key=lambda s: (-frequency[s], s))[:n])
    symbols = seen + [None] * (n - len(seen))
    ids = {s: i for i, s in enumerate(seen)}
    start = [0] * n
    source_order = sorted(range(n), key=lambda i: (-frequency[symbols[i]], i))
    for i, j in zip(source_order, sorted(range(n), key=lambda j: (-tables[0][j], j)), strict=True):
        start[i] = j
    starts = [tuple(start)]
    rng = Random(2372)
    for _ in range(15):
        shuffled = list(start)
        for _ in range(10):
            a, b = rng.sample(range(n), 2)
            shuffled[a], shuffled[b] = shuffled[b], shuffled[a]
        starts.append(tuple(shuffled))
    # Neighbor order is lexicographic in the pair of *sign* positions swapped.
    pairs = np.asarray(list(combinations(range(n), 2)), dtype=int)
    row = np.arange(len(pairs))
    for width in (2, 3):
        grams = Counter()
        for line in lines:
            for pos in range(len(line) - width + 1):
                chunk = line[pos:pos + width]
                if all(s in ids for s in chunk):
                    grams[tuple(ids[s] for s in chunk)] += 1
        if not grams:
            raise ValueError("empty fit-gram inventory")
        coordinates = np.array(list(grams))
        weights = np.array(list(grams.values()))
        table = np.asarray(tables[width - 1])

        def objective(hypotheses):
            subscripts = tuple(hypotheses[:, coordinates[:, i]] for i in range(width))
            return (table[subscripts] * weights).sum(axis=1)

        solutions = {}
        for perm in dict.fromkeys(starts):
            key = np.array(perm)
            score = objective(key[None, :])[0]
            for _ in range(100):
                neighbors = np.broadcast_to(key, (len(pairs), n)).copy()
                neighbors[row, pairs[:, 0]] = key[pairs[:, 1]]
                neighbors[row, pairs[:, 1]] = key[pairs[:, 0]]
                values = objective(neighbors)
                high = values.max()
                if high - score <= 1e-9:
                    break
                j = int(np.argmax(values >= high - 1e-9))
                key, score = neighbors[j], values[j]
            solutions[tuple(key.tolist())] = float(score)
        starts = sorted(solutions, key=lambda perm: (-round(solutions[perm], 9), perm))[:4]
    return {s: ALPHA[starts[0][i]] for i, s in enumerate(seen)}


@dataclass(frozen=True)
class Document:
    work: str
    witness: str
    address: str
    body: str
    boundaries: tuple

    @classmethod
    def make(cls, work, witness, address, words):
        return cls(work, witness, work + "/" + address, "".join(words),
                   tuple(accumulate(map(len, words), initial=0)))

    def whole_words(self, start, length):
        return {(a-start, b-start) for a, b in zip(self.boundaries, self.boundaries[1:])
                if start <= a < b <= start + length}


def signature(s):
    # First occurrence offsets encode equality without assuming any sign names.
    return tuple(s.index(ch) for ch in s)


def word_of(mask):
    return "".join(c for c in ALPHA if BITS[c] & mask)


@lru_cache(maxsize=100_000)
def possible_images(piece, canonical):
    """Union independently compatible plaintext rows for each known or fresh handle."""
    firsts = sorted(set(canonical))
    member = [0] * (1 + len(firsts))
    hit = False
    for candidate in product(*(OUTPUT[c] for c in piece)):
        if signature(candidate) != canonical:
            continue
        hit = True
        for j, idx in enumerate(firsts):
            for origin in READ[candidate[idx]]:
                member[j] |= BITS[origin]
        for origin in ALPHA:
            if any(f not in candidate for f in OUTPUT[origin]):
                member[-1] |= BITS[origin]
    return tuple(member) if hit else None


def forecast(catalog, prefix, n, key):
    """Search whole offsets. For a free key use all injective projected patterns."""
    keyed = key is not None
    rows = {} if not keyed else {s: READ[c] for s, c in key.items()}
    out = dict(prefix_length=len(prefix), candidates=None, work=None, address=None,
               location=None, letters=[None]*n, word_spans=[], possible_rows=rows)
    if keyed or not prefix:
        out["unmapped_prefix_signs"] = sorted(set(prefix) - rows.keys())
        if out["unmapped_prefix_signs"]:
            out["missing_fit"] = True
            return out
    if not prefix:
        return out
    canon = signature(prefix)
    unique = list(dict.fromkeys(prefix))
    row_union = [0] * (len(unique) + 1)
    last_loc = None
    works, addresses, availability = set(), set(), [set() for _ in range(n)]
    common_words = None
    total = 0
    for doc in catalog:
        if keyed:
            # Candidate offsets must belong to every shifted posting list.
            offsets = None
            for j, sign in enumerate(prefix):
                postings = {p-j for p, c in enumerate(doc.body) if p >= j and c in rows[sign]}
                offsets = postings if offsets is None else offsets.intersection(postings)
                if not offsets:
                    break
        else:
            offsets = range(len(doc.body)-len(prefix)+1)
        for start in offsets:
            end = start + len(prefix)
            if not keyed:
                mask = possible_images(doc.body[start:end], canon)
                if mask is None:
                    continue
                row_union = [a | b for a, b in zip(row_union, mask, strict=True)]
            total += 1
            works.add(doc.work)
            addresses.add(doc.address)
            last_loc = [doc.witness, doc.address, start]
            for j, choices in enumerate(availability):
                choices.add(doc.body[end+j:end+j+1] or None)
            if common_words is None:
                common_words = doc.whole_words(end, n)
            elif common_words:
                common_words.intersection_update(doc.whole_words(end, n))
    if not keyed:
        named = dict(zip(unique, row_union[:-1], strict=True))
        out["possible_rows"] = {s: word_of(named.get(s, row_union[-1])) for s in ALPHA}
    out.update(candidates=total, work=next(iter(works)) if len(works)==1 else None,
               address=next(iter(addresses)) if len(addresses)==1 else None,
               location=last_loc if total==1 else None,
               letters=[next(iter(s)) if len(s)==1 else None for s in availability],
               word_spans=[list(span) for span in sorted(common_words or ())])
    return out


def declare(forecast, signs):
    allowed = [set(forecast["possible_rows"].get(s, "")) for s in signs]
    letters = forecast["letters"]
    compatible = [v in possibilities for v, possibilities in zip(letters, allowed, strict=True)]
    singleton = [{v} == possibilities for v, possibilities in zip(letters, allowed, strict=True)]
    independent = {v for v, yes in zip(letters, singleton) if yes}
    missing = sorted(set(signs) - forecast["possible_rows"].keys())
    return dict(accepted=bool(forecast["address"]) and len(signs)==3 and all(compatible)
                and len(independent)>=2, compatible=compatible, independently_readable=singleton,
                unmapped_future=bool(missing), unmapped_future_signs=missing)


def flags(raw, location, catalog, references, fitting_bodies=None):
    """None for an uncheckable fit label; locate overlapping starts in every witness."""
    others = False
    if raw:
        for doc in catalog:
            i = doc.body.find(raw)
            if i >= 0 and ([doc.witness, doc.address, i] != location or raw in doc.body[i+1:]):
                others = True
                break
    return dict(in_virgil=bool(raw and raw in references[0]), in_aquinas=bool(raw and raw in references[1]),
                in_fit=(bool(raw and any(raw in body for body in fitting_bodies))
                        if fitting_bodies is not None or not raw else None),
                library_elsewhere=others)


def grade(pred, decl, truth):
    held = truth["truth"]
    forecast = pred["letters"]
    agreed = [a == b for a,b in zip(held, forecast, strict=True)]
    read = [a and b for a,b in zip(agreed, decl["independently_readable"], strict=True)]
    right_address = truth["kind"] == "present" and pred["address"] == truth["address"]
    opportunity = (truth["kind"] == "present" and not any(truth["flags"].values())
                   and pred["prefix_length"] > 0 and len(held) == 3)
    correct = decl["accepted"] and right_address and all(agreed)
    return dict(offers=1, **truth["flags"], clean=not any(truth["flags"].values()),
                clean_opportunity=opportunity, correct_address=right_address, correct_accepted=correct,
                clean_correct=opportunity and correct, false_accepted=decl["accepted"] and not correct,
                wrong_forecast_on_accepted_address=decl["accepted"] and right_address and not all(agreed),
                abstained=not decl["accepted"], unmapped_prefix=bool(pred.get("missing_fit")),
                unmapped_future=decl["unmapped_future"], unique_work=pred["work"] is not None,
                unique_passage=pred["address"] is not None, unique_location=bool(pred["location"]),
                correct_location=truth["kind"]=="present" and pred["location"]==truth["location"],
                candidates=pred["candidates"], forecasted=sum(v is not None for v in forecast),
                wrong_forecasts=sum(v is not None and not ok for v,ok in zip(forecast,agreed)),
                verified_letters=[v for v,ok in zip(forecast,read) if ok],
                words_available=len(truth["spans"]),
                words_verified=sum(right_address and span in pred["word_spans"] and all(read[slice(*span)])
                                   for span in truth["spans"]))


def endpoint(grades):
    def cases(who, key):
        return {k for k,g in grades[who].items() if g[key]}
    fit, oracle, prefix = [cases(who, "clean_correct") for who in ("fitted", "oracle", "prefix_only")]
    fit_wrong, oracle_wrong = [cases(who, "false_accepted") for who in ("fitted", "oracle")]
    geometry = {tuple(sorted(cases(who, "clean_opportunity"))) for who in grades}
    if len(geometry) != 1:
        raise ValueError("support differs by reader")
    support = len(geometry.pop())
    return dict(clean_opportunities=support, insufficient_support=support < 2,
                fitted_clean=len(fit), oracle_clean=len(oracle), prefix_only_clean=len(prefix),
                oracle_lacks_two_clean_correct=len(oracle)<2, shared_false=sorted(fit_wrong & oracle_wrong),
                fitted_only_false=sorted(fit_wrong - oracle_wrong), oracle_only_false=sorted(oracle_wrong-fit_wrong),
                fitted_missed_oracle_correct=sorted(oracle-fit),
                advance=support>=2 and len(fit)>=2 and len(fit)>len(prefix) and not fit_wrong)


def replay(history, catalog_rows, tables, references, fit_bodies=None):
    """After truth disclosure, compare all records; before release use toy bundles only.

    No filesystem access. Inputs must have been verified by the calling custodian.
    The seed is never required, and absent evidence for fit overlap is recorded.
    """
    catalog = [Document.make(*r) for r in catalog_rows]
    answers = history["answers"]
    block_ids = set(history["train"]["fit_lines"])
    discrepancy, checks, book = [], Counter(), {}
    unverified = []

    def check(category, where, actual, expected):
        checks[category] += 1
        if actual != expected:
            discrepancy.append(dict(check=category, where=where, replay=actual, stored=expected))

    for obj in (answers["truth"], answers["key"], history["prefix"], history["future"],
                history["fit"], history["grade"]):
        if set(obj) != block_ids:
            raise ValueError("incomplete block roster")
    cache = {}
    for block in sorted(block_ids):
        key = fit(history["train"]["fit_lines"][block], tables)
        check("fit", block, key, history["fit"][block])
        truth = answers["truth"][block]
        by_method = {}
        for mode,k in [("oracle", answers["key"][block]), ("fitted", key), ("prefix_only", None)]:
            grades = by_method[mode] = {}
            if mode == "oracle":
                predictions, decisions = answers["oracle_predictions"][block], answers["oracle_decisions"][block]
            else:
                predictions = history["predictions"][mode][block]
                decisions = history["decisions"][mode][block]
            stored_grade = history["grade"][block]["detail"][mode]
            for obj in (history["prefix"][block], history["future"][block], predictions, decisions, stored_grade):
                if set(truth) != set(obj):
                    raise ValueError("incomplete offer roster")
            for offer,t in truth.items():
                where = [block, mode, offer]
                item = history["prefix"][block][offer]
                prefix, n = item["prefix"], item["future_slots"]
                if mode == "prefix_only" and prefix:
                    unique = list(dict.fromkeys(prefix))
                    norm = dict(zip(unique, ALPHA))
                    canonical = "".join(norm[c] for c in prefix)
                    tag = canonical, n
                    if tag not in cache:
                        cache[tag] = forecast(catalog, canonical, n, None)
                    src = cache[tag]
                    src_rows = src["possible_rows"]
                    unused = ALPHA[len(unique)]
                    pred = {**src, "possible_rows": {s:src_rows[norm.get(s, unused)] for s in ALPHA}}
                else:
                    pred = forecast(catalog, prefix, n, k)
                check("predictions", where, pred, predictions[offer])
                declaration = declare(pred, history["future"][block][offer])
                check("declarations", where, declaration, decisions[offer])
                if mode == "oracle":
                    raw = t["plaintext_stretch"]
                    check("plaintext_width", where, len(raw), len(prefix) + n)
                    check("held_suffix", where, raw[len(prefix):], t["truth"])
                    actual_flags = flags(raw, t["location"], catalog, references,
                                         None if fit_bodies is None else fit_bodies[block])
                    if actual_flags["in_fit"] is None:
                        # Candidate superset: all the catalog's GEN/EXO ch. 1–16.
                        # A literal absence here proves absence from any selected fitting subset.
                        possible = any(d.work in ("GEN", "EXO") and
                                       1 <= int(d.address.rsplit("/",1)[1].split(".")[1]) <= 16
                                       and raw in d.body for d in catalog)
                        if not possible:
                            actual_flags["in_fit"] = False
                    for flag,v in actual_flags.items():
                        if v is None:
                            unverified.append([block, offer, flag])
                        else:
                            check("overlap_"+flag, where, v, t["flags"][flag])
                graded = grades[offer] = grade(pred, declaration, t)
                check("trial_grade", where, graded, stored_grade[offer])
        verdict = endpoint(by_method)
        check("block_grade", block, verdict, history["grade"][block]["decision"])
        book[block] = verdict
    return dict(checks=dict(checks), differences=discrepancy, blocks=book,
                custodian_attested_only=unverified)

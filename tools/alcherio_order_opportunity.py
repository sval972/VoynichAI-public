"""Test whether ordered lexical recurrence identifies known translated recipes within topics."""

from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np

from tools.f49_tally import MANIFEST, connect

ROOT = Path(__file__).resolve().parents[1]
XML = ROOT / "literature/raw/MARGIN_COLUMN/merr00_djvu.xml"
# Zero-based XML object indices. Coordinate bounds omit running heads and notes.
BOTTOM = [4400, 4400, 4650, 4650, 4250, 4250, 4650, 4650, 4650, 4650, 4650, 4650]
BLOCKS = [(3, 4, 5, 7, 9, 10), (11, 12, 13), (14, 15, 16, 17, 20)]


def read_recipes(pages, parity):
    docs = {}
    number = 0
    for i in range(360 + parity, 372, 2):
        for line in pages[i].findall(".//LINE"):
            y = int(line[0].attrib["coords"].split(",")[1])
            if not 615 < y < BOTTOM[i - 360]:
                continue
            text = " ".join(w.text or "" for w in line).strip()
            head = re.match(r"^(\d+)\s*[.]\s*(.*)", text)
            if head and int(head[1]) == number + 1:
                number += 1
                if number > 20:
                    return tokenize(docs)
                docs[number] = []
                text = head[2]
            if number:
                docs[number].append(text)
    raise ValueError("Failed to identify the start of entry 21")


def tokenize(docs):
    if set(docs) != set(range(1, 21)):
        raise ValueError("Unexpected entry numbers")
    return [words(lines) for lines in docs.values()]


def words(lines):
    return re.findall(r"[a-z]+", re.sub(r"-\s*\n", "", "\n".join(lines)).lower())


def duplicate_source_lengths(pages):
    result = {}
    for index, number, lang in (
        (378, 40, "en"),
        (379, 40, "la"),
        (394, 81, "en"),
        (395, 81, "la"),
    ):
        lines = []
        for line in pages[index].findall(".//LINE"):
            text = " ".join(w.text or "" for w in line).strip()
            if text.startswith(f"{number + 1}."):
                break
            if lines or text.startswith(f"{number}."):
                lines.append(text)
        if not lines or not text.startswith(f"{number + 1}."):
            raise ValueError("Unverified source boundaries")
        result[f"{number}/{lang}"] = len(words(lines))
    return result


def slot_counts():
    """Only paragraph boundaries and token counts leave the database."""
    meta = json.loads(MANIFEST.read_bytes())["f105"]
    if meta["split"] != "train" or set(meta["pages"]) != {"f105r", "f105v"}:
        raise ValueError("Unexpected development geometry")
    q = """SELECT json_extract(record_json,'$.locus_number') as n,json_extract(record_json,'$.paragraph_start'),
             json_array_length(record_json,'$.segments') FROM loci
             WHERE folio_group='f105' AND split='train' AND page=? AND source_id=?
             AND locus_type='P0' ORDER BY cast(n as integer)"""
    budgets = []
    with connect() as db:
        for page in ("f105r", "f105v"):
            witnesses = []
            for wit in ("IT", "ZL"):
                paragraphs = {}
                for n, start, count in db.execute(q, (page, wit)):
                    if start:
                        first = n
                        paragraphs[first] = 0
                    paragraphs[first] += count
                witnesses.append(paragraphs)
            a, b = witnesses
            if list(a) != list(b) or len(a) != 10:
                raise ValueError("Incompatible paragraph geometry")
            budgets.extend(min(a[k], b[k]) for k in a)
    return budgets


def shared_graph(docs, lengths):
    # Skip the first eight words to suppress shared heading syntax. A short
    # paragraph contributes only what actually fits. No equivalent-word dictionary.
    bags = [set(row[8:limit]) for row, limit in zip(docs, lengths, strict=True)]
    df = Counter(w for bag in bags for w in bag)
    rare = [{w for w in bag if 2 <= df[w] <= 6} for bag in bags]
    return np.array([[len(a & b) for b in rare] for a in rare], dtype=int)


def evaluate(latin, english):
    groups = [[i - 1 for i in block] for block in BLOCKS]
    cross = np.triu(np.ones_like(latin), 1)
    for block in groups:
        cross[np.ix_(block, block)] = 0
    source = cross * latin
    identity = np.arange(len(latin))

    def score(mapping):
        return int((source * english[np.ix_(mapping, mapping)]).sum())

    true = score(identity)
    outcomes = []
    for block in groups:
        scores = []
        wrong_pairs = []
        for perm in permutations(block):
            mapping = identity.copy()
            mapping[block] = perm
            scores.append(score(mapping))
        for a, b in combinations(block, 2):
            mapping = identity.copy()
            mapping[[a, b]] = [b, a]
            value = score(mapping)
            wrong_pairs.append([a + 1, b + 1, value])
        outcomes.append(
            dict(
                items=[i + 1 for i in block],
                total=len(scores),
                equal=sum(v == true for v in scores),
                better=sum(v > true for v in scores),
                best_swap=max(wrong_pairs, key=lambda row: row[2]),
            )
        )
    return dict(correct=true, blocks=outcomes)


def fixed_slot_check(la, en, budgets):
    # The known source is complete. Give each English item its destination's
    # own space when testing a false order. This preserves the page geometry.
    latin = shared_graph(la, [10000] * 20)
    blocks = [[i - 1 for i in b] for b in BLOCKS]
    cross = np.triu(np.ones_like(latin), 1)
    for b in blocks:
        cross[np.ix_(b, b)] = 0

    def grade(order):
        other = shared_graph([en[i] for i in order], budgets)
        return int((cross * latin * other).sum())

    identity = list(range(20))
    true = grade(identity)
    counts = []
    for block in blocks:
        outcomes = []
        for perm in permutations(block):
            order = identity.copy()
            for dest, src in zip(block, perm, strict=True):
                order[dest] = src
            outcomes.append(grade(order))
        counts.append(
            dict(
                total=len(outcomes),
                tied=outcomes.count(true),
                better=sum(v > true for v in outcomes),
                best=max(outcomes),
            )
        )
    return dict(correct=true, blocks=counts)


def normalized_check(la, en, budgets):
    """Keep the observed passages fixed and permute the proposed source assignments."""

    def cosine(graph):
        norm = np.sqrt(np.outer(graph.diagonal(), graph.diagonal()))
        return np.divide(graph, norm, out=np.zeros_like(norm), where=norm > 0)

    source = cosine(shared_graph(la, [10000] * 20))
    observed = cosine(shared_graph(en, budgets))
    groups = [[i - 1 for i in b] for b in BLOCKS]
    cross = np.triu(np.ones_like(observed), 1)
    for b in groups:
        cross[np.ix_(b, b)] = 0
    target = cross * observed
    true = (source * target).sum()
    output = []
    for group in groups:
        ranks = Counter()
        for perm in permutations(group):
            order = np.arange(20)
            order[group] = perm
            difference = (source[np.ix_(order, order)] * target).sum() - true
            ranks[
                "tied"
                if abs(difference) < 1e-9
                else "better"
                if difference > 0
                else "lower"
            ] += 1
        output.append(dict(ranks))
    # All 720 x 6 x 120 assignments. Since internal edges were masked, each
    # contribution depends on at most two of the three permutations.
    orders = [np.array(list(permutations(b))) for b in groups]
    fixed = sorted(set(range(20)).difference(*groups))
    joint = np.zeros(tuple(map(len, orders)))
    for i, (b, assignments) in enumerate(zip(groups, orders, strict=True)):
        anchor = sum(
            source[assignments[:, k], f] * observed[pos, f]
            for k, pos in enumerate(b)
            for f in fixed
        )
        shape = [1, 1, 1]
        shape[i] = len(assignments)
        joint += anchor.reshape(shape)
        for j in range(i + 1, len(groups)):
            other = orders[j]
            pair = sum(
                source[assignments[:, k, None], other[None, :, m]] * observed[pos, q]
                for k, pos in enumerate(b)
                for m, q in enumerate(groups[j])
            )
            dims = shape.copy()
            dims[j] = len(other)
            joint += pair.reshape(dims)
    # Fixed/fixed edges are constant and can be left out of every score.
    difference = joint - joint[0, 0, 0]
    return dict(
        blocks=output,
        total=int(joint.size),
        at_least_correct=int(np.count_nonzero(difference >= -1e-9)),
    )


def duplicate_capacity():
    """Report only sizes of paragraphs with matching starts and next boundaries."""
    meta = json.loads(MANIFEST.read_bytes())
    sizes = []
    query = """SELECT cast(json_extract(record_json,'$.locus_number') as int) as n,
        json_extract(record_json,'$.paragraph_start'), json_array_length(record_json,'$.segments')
        FROM loci WHERE folio_group=? AND split=? AND page=? AND source_id=? AND locus_type='P0'
        ORDER BY n"""
    with connect() as db:
        for num in range(103, 117):
            group = f"f{num}"
            entry = meta.get(group, {})
            if entry.get("split") not in {"train", "validation"}:
                continue
            for page in entry["pages"]:
                witnesses = []
                for witness in ("IT", "ZL"):
                    counts = {}
                    active = None
                    for n, start, count in db.execute(
                        query, (group, entry["split"], page, witness)
                    ):
                        if start:
                            active = n
                            counts[n] = 0
                        if active is not None:
                            counts[active] += count
                    keys = list(counts)
                    witnesses.append(
                        {(n, end): counts[n] for n, end in zip(keys, keys[1:] + [None])}
                    )
                a, b = witnesses
                sizes.extend((page, a[k], b[k]) for k in a.keys() & b.keys())
    result = {"equal_start_next_start": len(sizes)}
    for lo, hi in ((65, 70), (62, 73), (50, 90)):
        selected = [p for p, a, b in sizes if lo <= a <= hi and lo <= b <= hi]
        possible = [p for p, a, b in sizes if max(a, b) >= lo and min(a, b) <= hi]
        result[f"{lo}-{hi}"] = dict(
            both_inside=dict(sorted(Counter(selected).items())),
            interval_intersects=dict(sorted(Counter(possible).items())),
        )
    return result


def main():
    pages = ET.parse(XML).findall(".//OBJECT")
    en, la = (read_recipes(pages, p) for p in (0, 1))
    budgets = slot_counts()
    results = {}
    for label, lengths in (
        ("all_available", [10000] * 20),
        ("native_length_cap", budgets),
    ):
        results[label] = evaluate(shared_graph(la, lengths), shared_graph(en, lengths))
    results["complete_source_fixed_destination_space"] = fixed_slot_check(
        la, en, budgets
    )
    results["complete_source_fixed_target_cosine"] = normalized_check(la, en, budgets)
    print(
        json.dumps(
            dict(
                paragraph_capacity=budgets,
                results=results,
                duplicate_source_lengths=duplicate_source_lengths(pages),
                duplicate_opportunity=duplicate_capacity(),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

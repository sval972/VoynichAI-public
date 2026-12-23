"""Exposed historical support only. Keep lexical and phonetic labels off predictors."""
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random

SOURCE = Path("literature/sources/linear_b_20261201")


def table_probe(seed, broken=False):
    # Equality of the printed signs only, Judson Table 1.1, left to right.
    # A row records base-final, oblique-penultimate, two different suffix signs.
    table = [(0, 1, 10, 11), (2, 3, 10, 11), (2, 3, 10, 11),
             (4, 5, 10, 11), (6, 7, 10, 11), (8, 9, 10, 11)]
    if broken:
        # Cycle the four singletons' penultimates; preserve every slot count,
        # shared ending template and repeated pair. Change four consonant links.
        permutation = {1:5, 5:7, 7:9, 9:1}
        table = [(b,permutation.get(c,c),a,z) for b,c,a,z in table]
    alphabet = Random(seed).sample(range(1000, 99999), 12)
    coded = [tuple(alphabet[s] for s in row) for row in table]
    result = Counter()
    for i, (base, changed, suffix_a, suffix_b) in enumerate(coded):
        training = coded[:i] + coded[i+1:]
        for slot, answer in ((2, suffix_a), (3, suffix_b)):
            choices = {row[slot] for row in training}
            result["template_correct"] += choices == {answer}
        # Both oblique forms hidden at this position; only the base is known.
        choices = {row[1] for row in training if row[0] == base}
        result["transition_correct"] += choices == {changed}
        result["transition_abstentions"] += not choices
    return dict(result)


def main():
    receipts = json.loads((SOURCE/"receipt.json").read_bytes())["sources"]
    hashes = {r["file"]:r["sha256"] for r in receipts}
    for name in ("damos-720.json","damos.html","wiktextract.jsonl"):
        if sha256((SOURCE/name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Historical input changed: {name}")
    rows = list(map(json.loads, (SOURCE/"wiktextract.jsonl").read_bytes().splitlines()))
    families = defaultdict(set)
    n_senses = n_refs = 0
    for entry in rows:
        for sense in entry["senses"]:
            if sense.get("form_of"):
                n_senses += 1
                n_refs += any(ex.get("ref") for ex in sense.get("examples", []))
            for parent in sense.get("form_of", []):
                families[parent["word"]].update((entry["word"], parent["word"]))
    probe = table_probe(20261201)
    assert probe == table_probe(42917) == dict(template_correct=12,
        transition_correct=2, transition_abstentions=4)
    assert probe == table_probe(20261201, broken=True)
    # Upper support before tablet, grammatical-slot or rival restrictions.
    # Merge explicit lexical variants on the custodian side before crediting
    # a transition as independently available in another family.
    parent = {w:w for w in families}
    def root(w):
        while parent[w] != w:
            w = parent[w]
        return w
    for entry in rows:
        if entry["word"] in parent:
            for sense in entry["senses"]:
                for alt in sense.get("alt_of", []):
                    if alt["word"] in parent:
                        parent[root(entry["word"])] = root(alt["word"])
    alphabet = sorted({c for forms in families.values() for w in forms for c in w})
    code = dict(zip(alphabet, Random(7264).sample(range(1000,99999),len(alphabet))))
    transitions = defaultdict(set)
    for head, forms in families.items():
        for form in forms - {head}:
            transitions[code[head[-1]],code[form[-1]]].add(root(head))
    counts = dict(source_sha256=hashes,
        dictionary_records=len(rows), form_of_senses=n_senses,
        senses_with_example_reference=n_refs, distinct_headword_groups=len(families),
        forms_per_group=dict(Counter(map(len, families.values()))),
        merged_families=len({root(w) for w in parent}),
        distinct_final_transitions=len(transitions),
        transitions_in_multiple_independent_families=sum(len(fs)>1 for fs in transitions.values()),
        known_table=probe)
    return counts


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))

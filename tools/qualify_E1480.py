"""Reproduce the entirely owned end-to-end qualification for E1480."""
from collections import Counter
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as study


def fixture():
    alphabet = sorted(study.base.ALPHABET)
    def word(n, marker):
        signs = []
        for _ in range(4):
            n, j = divmod(n, len(alphabet))
            signs.append(alphabet[j])
        return marker+"".join(signs)
    frame, annotations = [], {}
    for i in range(300):
        g = i % 30
        group = f"owned_group_{g}"
        annotations[group] = None if g == 29 else "A" if g % 2 == 0 else "B"
        words = ["ad", *[word(4*i+j, "a" if g % 2 == 0 else "o") for j in range(4)]]
        frame.append(dict(source_index=i, locus=f"owned.{i}", page=f"owned_page_{g}", group=group,
                          fold=g % 5, line=" ".join(words), K=len(words), glyphs=sum(map(len, words))))
    return frame, annotations


def main():
    frame, annotations = fixture()
    split = {r["group"]: dict(split="train", pages=[r["page"]]) for r in frame}
    folds = {r["group"]: r["fold"] for r in frame}
    counts = Counter(r["group"] for r in frame)
    metadata = dict(passes=True, joins=[], teachers={}, classification={})
    for view in study.base.VIEWS:
        witness = view.split("_")[0]
        metadata["teachers"][witness] = annotations
        metadata["joins"].extend({k: r[k] for k in ("source_index", "locus", "page", "group", "fold")} | dict(view=view) for r in frame)
        for group, label in annotations.items():
            metadata["classification"][f"{witness}:{group}"] = dict(
                group=group, source=witness, teacher=label, records=counts[group],
                reason="ALL_KNOWN_SAME" if label else "UNKNOWN_OR_MIXED", L_codes=[label],
                L_states={"known" if label else "unknown": counts[group]})
        assert study.labels(metadata, view, split, folds) == annotations
    study.base.validate_frame(frame, split, folds, study.base.ALPHABET)
    bad_split = {g: dict(r) for g, r in split.items()}
    bad_split[frame[0]["group"]]["split"] = "val"
    try:
        study.labels(metadata, study.base.VIEWS[0], bad_split, folds)
    except AssertionError:
        pass
    else:
        raise AssertionError("Owned protected-role mutation was admitted")
    results = {}
    for audit in (False, True):
        start = monotonic()
        support, prepared = study.prepare(frame, annotations, audit)
        assert support["passes"]
        changed = dict(annotations)
        for r in frame:
            if r["fold"] == 0:
                changed[r["group"]] = "B" if annotations[r["group"]] == "A" else "A"
        _, other = study.prepare(frame, changed, audit)
        for key in ("counts", "classes", "groups", "probability", "train"):
            assert prepared[0][key] == other[0][key], "Query label affected its held-fold fit"
        results[audit] = study.score_view(support, prepared, audit, 1480000, lambda: None, lambda data: None)
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1480/owned_{phase}.json.gz", results[audit], True)
        study.base.write(f"logs/E1480/owned_{phase}_qualification.json", dict(seconds=elapsed, support=support,
                         generated_hashes=117, bytes=len(study.encode(results[audit])), query_label_isolation=True,
                         protected_mutation_refused=True, unknown_class_retained=True))
        print(f"owned {phase}: {elapsed:.3f} seconds, {support['words']} words", flush=True)
    study.prior.compare(results[False], results[True])
    print("Owned profile, sparse-pair, score and cohort agreement passed", flush=True)


if __name__ == "__main__":
    main()

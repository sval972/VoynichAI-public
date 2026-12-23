"""Freeze full-TRAIN profile/pair laws and transport them under standing VAL authority."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import io
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as prior
from tools import E1307 as scope

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1481"
TRAIN_REG = "data/metadata/E1481_train_registration.json"
VAL_REG = "data/metadata/E1481_registration.json"
AUTH = "data/metadata/E1481_standing_authority_application.json"
GRANT = scope.transport.GRANT
CAP, SECONDS = prior.CAP, 600
EXPECTED = {"ZL_EVA": (307, 10962), "IT_EVA": (702, 26562)}


def model_path(phase):
    return f"{OUT}/TRAIN_{phase}.json.gz"


def build_model(bundle, audit):
    alphabet = bundle["alphabet"]
    assert alphabet == sorted(base.ALPHABET)
    counts = Counter(bundle["counts"])
    classes = {label: Counter(bundle["classes"][label]) for label in ("A", "B")}
    assert counts and all(type(n) is int and n > 0 and w and set(w) <= set(alphabet) for w, n in counts.items())
    assert all(n <= counts[w] for c in classes.values() for w, n in c.items())
    assert not ((classes["A"]+classes["B"])-counts)
    components = [prior.ProfileLaw(counts, classes[c], alphabet, audit) for c in ("A", "B")]
    return prior.MixtureLaw(components, Fraction(bundle["prior_A_exact"]), audit)


def full_counts(frame, annotations, audit):
    records = [(r, r["line"].split(" ")[1:]) for r in frame]
    counts, classes = Counter(), {c: Counter() for c in ("A", "B")}
    if audit:
        for row, words in reversed(records):
            for word in reversed(words):
                counts[word] += 1
                if annotations[row["group"]] in classes:
                    classes[annotations[row["group"]]][word] += 1
    else:
        counts = Counter(w for _, words in records for w in words)
        classes = {c: Counter(w for r, words in records if annotations[r["group"]] == c for w in words) for c in classes}
    groups = {c: sorted({r["group"] for r, _ in records if annotations[r["group"]] == c}) for c in classes}
    folds = {c: sorted({r["fold"] for r, _ in records if annotations[r["group"]] == c}) for c in classes}
    support = {c: dict(groups=len(groups[c]), folds=len(folds[c]), words=classes[c].total()) for c in classes}
    probability = Fraction(len(groups["A"])+1, sum(map(len, groups.values()))+2)
    bundle = dict(alphabet=sorted(base.ALPHABET), counts=dict(counts), classes={c: dict(n) for c, n in classes.items()},
                  class_groups=groups, class_folds=folds, prior_A_exact=str(probability),
                  train_groups=sorted({r["group"] for r, _ in records}),
                  identities=[{k: r[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                              dict(word_digest=sha256(encode(words)).hexdigest(), tail_words=len(words)) for r, words in records])
    passes = all(r["groups"] >= 5 and r["folds"] >= 3 and r["words"] >= 100 for r in support.values())
    return bundle, [w for _, w in records], dict(classes=support, lines=len(records), words=counts.total(), passes=passes)


def train(read, audit, budget, checkpoint):
    metadata = json.loads(read(prior.META))
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for view in base.VIEWS:
        frame = json.loads(read(f"results/E1165/v1/{view}/frame.json.gz"))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        annotations = prior.labels(metadata, view, split, folds)
        keys = ("source_index", "locus", "page", "group", "fold")
        actual = [{k: r[k] for k in keys} for r in frame]
        joined = [{k: r[k] for k in keys} for r in metadata["joins"] if r["view"] == view]
        assert sorted(actual, key=lambda r: r["source_index"]) == sorted(joined, key=lambda r: r["source_index"])
        prepared[view] = full_counts(frame, annotations, audit)
    assert all(d[2]["passes"] for d in prepared.values()), "Full-TRAIN profile support failed"
    views = {}
    for view, (bundle, lines, support) in prepared.items():
        budget()
        model = build_model(bundle, audit)
        weights, certificate = prior.prior.fit_weights(lines, model, 3)
        bundle.update(weights=weights, fits=dict(pair=certificate), support=support)
        views[view] = bundle
        checkpoint(dict(view=view, support=support, fits=bundle["fits"], prior_A_exact=bundle["prior_A_exact"]))
    return dict(outcome="TRAIN_FIT", views=views)


def ready(rows, counts):
    novel_groups, groups, words, novel = set(), set(), 0, 0
    identities = []
    for row in rows:
        tail = row["tail"].split(" ")
        assert len(tail) == row["K"]-1
        flags = [w not in counts for w in tail]
        words += len(tail)
        novel += sum(flags)
        groups.add(row["group"])
        if any(flags):
            novel_groups.add(row["group"])
        identities.append({k: value for k, value in row.items() if k != "tail"} |
                          dict(novel=flags, word_digest=sha256(encode(tail)).hexdigest()))
    support = dict(lines=len(rows), words=words, groups=len(groups), novel_words=novel, novel_groups=len(novel_groups),
                   passes=words >= 500 and len(groups) >= 12 and novel >= 200 and len(novel_groups) >= 10)
    return dict(support=support, records=identities)


def score(rows, data, bundle, audit, seed, budget, checkpoint):
    model, weights = build_model(bundle, audit), bundle["weights"]
    assert len(weights) == 3 and min(weights) >= 0 and weights[0] > 0 and abs(sum(weights)-1) < 1e-12
    strata = {s: defaultdict(list) for s in ("all", "novel")}
    records = {r["source_index"]: r for r in data["records"]}
    for row in rows:
        budget()
        words = row["tail"].split(" ")
        profile = prior.profile_prefixes(words, model, audit)
        pair = [prior.prior.mixture_log(sums, comb(k, 2), comb(len(words), 2), weights)
                for k, sums in enumerate(prior.prior.pair_prefixes(words, model))]
        output = records[row["source_index"]]
        gains = []
        for k, is_novel in enumerate(output["novel"]):
            p, q = (profile[k+1]-profile[k])/prior.LN2, (pair[k+1]-pair[k])/prior.LN2
            values = [p-q, p, q]
            gains.append(values)
            strata["all"][row["group"]].append(values)
            if is_novel:
                strata["novel"][row["group"]].append(values)
        output["scores"] = gains
        checkpoint(dict(source_index=row["source_index"], group=row["group"], words=len(words)))
    return data | dict(summaries={s: prior.summarize(groups, audit, seed) for s, groups in strata.items()})


def decision(views):
    def wins(metric, sign=1):
        return all(sign*d["summaries"][s][metric]["mean"] > .01 and
                   sign*d["summaries"][s][metric]["low" if sign == 1 else "high"] > 0
                   for d in views.values() for s in ("all", "novel"))
    if wins("profile_pair") and wins("profile_iid"):
        return "PROFILE_TRANSPORT"
    if wins("profile_pair", -1) and wins("pair_iid"):
        return "PAIR_TRANSPORT"
    if all(-.01 <= d["summaries"][s]["profile_pair"]["low"] and d["summaries"][s]["profile_pair"]["high"] <= .01
           for d in views.values() for s in ("all", "novel")):
        return "SMALL_GAPS"
    return "UNRESOLVED"


def validate_model_groups(model, split, grant):
    assert model["outcome"] == "TRAIN_FIT" and set(model["views"]) == set(base.VIEWS)
    for bundle in model["views"].values():
        groups = set(bundle["train_groups"])
        assert groups and not groups.intersection(grant["groups"])
        assert all(split[g]["split"] == "train" for g in groups)
        assert {r["group"] for r in bundle["identities"]} == groups
        for row in bundle["identities"]:
            assert row["page"] in split[row["group"]]["pages"]
        assert bundle["support"]["passes"] and bundle["fits"]["pair"]["gap"] <= 1.01e-7


def evaluate(read, audit, budget, checkpoint, grant):
    phase = "auditor" if audit else "producer"
    model = json.loads(read(model_path(phase)))
    split = base.load("data/metadata/folio_split.json")
    validate_model_groups(model, split, grant)
    parser = scope.transport.oracle.project if audit else scope.transport.production.project
    prepared = {}
    for view in base.VIEWS:
        rows = parser(io.BytesIO(read(scope.val_path(view))), grant, split, base.ALPHABET)
        assert (len(rows), sum(r["observed_glyphs"] for r in rows)) == EXPECTED[view]
        assert {r["group"] for r in rows} == set(grant["groups"])
        prepared[view] = rows, ready(rows, model["views"][view]["counts"])
    if not all(data["support"]["passes"] for _, data in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (_, d) in prepared.items()})
    views = {view: score(rows, data, model["views"][view], audit, 1481000+i, budget,
                         lambda record: checkpoint(dict(view=view, **record)))
             for i, (view, (rows, data)) in enumerate(prepared.items())}
    return dict(outcome=decision(views), views=views)


def check_validation_registration(reg, grant, auth):
    scope.check_scope(reg, grant, auth)
    assert auth["registration_sha256"] == base.sha(VAL_REG) and auth["standing_grant_sha256"] == base.sha(GRANT)
    assert auth["question_item_id"] == grant["question_item_id"]
    assert auth["models"] == reg["models"]
    audited = base.load(f"{OUT}/TRAIN_auditor_complete.json")
    assert audited["status"] == "AUDIT_PASS" and audited["outcome"] == "TRAIN_FIT"
    for phase in ("producer", "auditor"):
        receipt = base.load(f"{OUT}/TRAIN_{phase}_complete.json")
        assert reg["models"][phase] == receipt["outputs"] and set(receipt["outputs"]) == {model_path(phase)}


def selfcheck(audit):
    return prior.selfcheck(audit)


def main(stage, audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    if stage == "TRAIN":
        reg = base.load(TRAIN_REG)
        assert reg["sources"] == prior.sources()
        allowed, grant = reg["sources"][phase], None
    else:
        reg, grant, auth = (base.load(p) for p in (VAL_REG, GRANT, AUTH))
        check_validation_registration(reg, grant, auth)
        allowed = reg["models"][phase] | grant["sources"]
    assert reg["owned_archive_bytes"] == owned_bytes
    for path, digest in reg["bindings"].items():
        assert base.sha(path) == digest, path
    if preflight:
        print(f"{stage}/{phase}: frozen model construction and exact scope passed")
        return
    mark = f"{OUT}/{stage}_{phase}"
    base.write(mark+"_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    def budget():
        assert time.monotonic()-start < SECONDS
    try:
        with (ROOT/(mark+"_source_journal.jsonl")).open("x", encoding="utf8") as journal, \
             (ROOT/(mark+"_progress.jsonl")).open("x", encoding="utf8") as progress:
            def checkpoint(data):
                raw = encode(data)
                assert progress.tell()+len(raw) < CAP
                progress.write(raw.decode())
                progress.flush()
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                if path.endswith(".gz"):
                    cap = 64*1024**2 if grant and path in grant["sources"] else 8*1024**2
                    return archive.read_once(path, allowed[path], cap=cap)
                raw = (ROOT/path).read_bytes()
                assert len(raw) < 4*1024**2 and sha256(raw).hexdigest() == allowed[path]
                return raw
            result = train(read, audit, budget, checkpoint) if stage == "TRAIN" else evaluate(read, audit, budget, checkpoint, grant)
        assert set(consumed) == set(allowed)
        compared = None
        if audit:
            path = f"{OUT}/{stage}_producer.json.gz"
            receipt = base.load(f"{OUT}/{stage}_producer_complete.json")
            assert receipt["status"] == "COMPLETE" and set(receipt["outputs"]) == {path}
            other = json.loads(archive.read_once(path, receipt["outputs"][path], cap=CAP))
            prior.prior.compare(result, other)
            compared = dict(path=path, digest=receipt["outputs"][path], reads=1)
        raw = encode(result)
        assert len(raw)+(ROOT/(mark+"_progress.jsonl")).stat().st_size < CAP
        output = mark+".json.gz"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        budget()
        views = {v: {k: d[k] for k in ("support", "summaries") if k in d} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", stage=stage, outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, sources_consumed=consumed, owned_producer_comparison=compared,
                       archive_bytes=len(raw), seconds=time.monotonic()-start)
        base.write(mark+"_complete.json", receipt)
        print(f"{stage}/{phase}: {receipt['status']} {receipt['outcome']}, {receipt['seconds']:.2f} seconds")
    except BaseException as error:
        base.write(mark+"_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("TRAIN" if "--train" in sys.argv else "VAL", "--audit" in sys.argv, "--preflight" in sys.argv)

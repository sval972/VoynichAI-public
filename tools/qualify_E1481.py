"""Owned-data fit, serialization and protected-scope transport qualification."""
import gzip
import io
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1481 as study
from tools.qualify_E1480 import fixture


def validation_fixture(bundle):
    groups = [f"v{i}" for i in range(17)]
    pages = [g+face for g in groups for face in ("r", "v")]
    grant = dict(groups=groups, pages=pages)
    split = {g: dict(split="validation", pages=[g+"r", g+"v"]) for g in groups}
    known = sorted(bundle["counts"])
    ledger = []
    for i in range(340):
        group = groups[i % 17]
        page = group+("r" if i % 2 else "v")
        a, b = known[i % len(known)], known[(i+1) % len(known)]
        words = [a, "q" if i % 50 == 0 else "q"+a, b, "q"+b]
        for j, word in enumerate(words, 1):
            q = word.startswith("q")
            base = list(word[1:] if q else word)
            row = dict(source_index=i, locus=f"{page}.owned{i}", index=j, page=page, group=group, base=base,
                       role="OWNED", q=q, y=bool(i % 2), excluded=not base, analysis_role="validation")
            ledger.append(json.dumps(row, separators=(",", ":")).encode()+b"\n")
    return b"".join(ledger), grant, split


def main():
    frame, annotations = fixture()
    results, bundles = {}, {}
    for audit in (False, True):
        start = monotonic()
        bundle, lines, support = study.full_counts(frame, annotations, audit)
        assert support["passes"]
        model = study.build_model(bundle, audit)
        weights, certificate = study.prior.prior.fit_weights(lines, model, 3)
        bundle.update(weights=weights, fits=dict(pair=certificate), support=support)
        raw_model = study.encode(bundle)
        restored = json.loads(gzip.decompress(gzip.compress(raw_model, mtime=0)))
        assert restored == bundle
        other = study.build_model(restored, audit)
        for word in list(bundle["counts"])[:10]+["q", "qao"]:
            assert abs(model.word_log(word)-other.word_log(word)) < 1e-12
        raw, grant, split = validation_fixture(bundle)
        parser = study.scope.transport.oracle.project if audit else study.scope.transport.production.project
        rows = parser(io.BytesIO(raw), grant, split, study.base.ALPHABET)
        assert len(rows) == 340 and rows[0]["tail"].split(" ")[1] == "q"
        data = study.ready(rows, restored["counts"])
        assert data["support"]["passes"] and data["support"]["novel_words"] == 680
        results[audit] = study.score(rows, data, restored, audit, 1481000, lambda: None, lambda record: None)
        bundles[audit] = bundle
        forbidden = b'{"source_index":0,"locus":"f57r.owned","index":1,"page":"f57r","group":"f57","base":FORBIDDEN_BODY'
        try:
            parser(io.BytesIO(forbidden), grant, split, study.base.ALPHABET)
        except (AssertionError, ValueError) as error:
            assert type(error) is AssertionError if audit else str(error) == "Outside exact derived-VAL scope"
        else:
            raise AssertionError("Closed-group prefix reached the spelling body")
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1481/owned_{phase}.json.gz", dict(model=bundle, result=results[audit]), True)
        study.base.write(f"logs/E1481/owned_{phase}_qualification.json", dict(seconds=elapsed, train_lines=300,
                         train_words=1200, validation_lines=340, validation_words=1360, novel_words=680,
                         model_roundtrip=True, empty_base_q_retained=True, closed_prefix_refused_before_decode=True,
                         bytes=len(study.encode(results[audit]))))
        print(f"owned {phase}: {elapsed:.3f} seconds, complete fit and transport passed", flush=True)
    study.prior.prior.compare(bundles[False], bundles[True])
    study.prior.prior.compare(results[False], results[True])
    # The real standing authority is metadata. No protected source is touched.
    grant = study.base.load(study.GRANT)
    reg = {k: grant[k] for k in ("sources", "groups", "pages")}
    reg["passes_per_file"] = dict(producer=1, auditor=1)
    auth = dict(reg, status="APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY", not_a_new_human_reply=True)
    study.scope.check_scope(reg, grant, auth)
    bad = dict(reg, groups=reg["groups"]+["f57"])
    try:
        study.scope.check_scope(bad, grant, auth)
    except AssertionError:
        pass
    else:
        raise AssertionError("Owned scope expansion was admitted")
    print("Owned models, complete word scores and exact scope agree", flush=True)


if __name__ == "__main__":
    main()

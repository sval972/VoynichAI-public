"""Test the previous word ending as a second-glyph predictor."""

from collections import defaultdict
from math import fsum, log2
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1272 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1342"
REG = "data/metadata/E1342_registration.json"


def prepare(frame, audit):
    rows, excluded_lines, excluded_targets = [], [], []
    for line in frame:
        ident = {key: line[key] for key in prior.IDENTITY}
        if line["group"] in base.EXCLUDED_GROUPS:
            excluded_lines.append(dict(ident, reason="EXTERNAL_A2_FIT_GROUP"))
            continue
        words = [base.segment(word, audit) for word in line["line"].split(" ")]
        if any(word is None for word in words):
            excluded_lines.append(dict(ident, reason="UNSUPPORTED_UNIT_IN_LINE"))
            continue
        if len(words) < 3:
            excluded_lines.append(dict(ident, reason="NO_THREE_WORD_WINDOW"))
        triples = ((words[i-2], words[i-1], words[i]) for i in range(2, len(words))) if audit else zip(words, words[1:], words[2:])
        for index, (far, near, target) in enumerate(triples, 2):
            row = dict(ident, word_index=index)
            if len(target) < 2:
                excluded_targets.append(dict(row, reason="NO_SECOND_GLYPH"))
                continue
            ctx = [target[0], min(len(far), 3), min(len(near), 3), min(len(target), 3), index == len(words)-1]
            rows.append(dict(row, context=ctx, near=near[-1] == "y", far=far[-1] == "y", target=target[1]))
    return rows, dict(excluded_lines=excluded_lines, excluded_targets=excluded_targets)


def assess(frame, audit, budget):
    rows, result = prepare(frame, audit)
    models = prior.fit(rows, audit)
    if audit:
        for model in models:
            prior.certify_marginal(model)
            budget()
    cache = {}
    supported = []
    varying = []
    for row in rows:
        budget()
        context, fold = tuple(row["context"]), row["fold"]
        key = (fold, context, row["near"], row["far"])
        if key not in cache:
            cache[key] = prior.probabilities(context, key[2:], models[fold], audit)
        counts, vectors = cache[key]
        row["off_fold_feature_counts"] = counts
        if min(counts) >= 5:
            supported.append(row["group"])
            if row["near"] != row["far"] and vectors[0] != vectors[1]:
                varying.append(row["group"])
    support = dict(targets=len(rows), groups=len({r["group"] for r in rows}), both_seen=len(supported),
                   both_seen_groups=len(set(supported)), varying=len(varying), varying_groups=len(set(varying)))
    support["passes"] = (len(supported) >= 400 and len(set(supported)) >= 20 and
                         len(varying) >= 200 and len(set(varying)) >= 15)
    result.update(ledger=rows, support=support)
    return result, cache


def evaluate(result, cache, audit, index, budget):
    groups, scored = defaultdict(list), []
    for row in result["ledger"]:
        budget()
        vectors = cache[row["fold"], tuple(row["context"]), row["near"], row["far"]][1]
        i = prior.ALPHABET.index(row["target"])
        p = {model: vector[i] for model, vector in zip(prior.MODELS, vectors, strict=True)}
        gains = {a+"_"+b: log2(float(p[a]/p[b])) for a, b in prior.CONTRASTS}
        groups[row["group"]].append(gains)
        scored.append(dict(source_index=row["source_index"], word_index=row["word_index"],
                           probabilities={k: str(v) for k, v in p.items()}, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result["scored"] = scored
    result["contrasts"] = {}
    for a, b in prior.CONTRASTS:
        key = a+"_"+b
        data = [dict(group=g, glyphs=len(rows), gain_bits=fsum(r[key] for r in rows))
                for g, rows in sorted(groups.items())]
        result["contrasts"][key] = sampler(data, 1342000+index)
    return {key: item["summary"] for key, item in result["contrasts"].items()}


def decision(summaries):
    if not summaries:
        return "UNASSESSABLE_CARRY_SUPPORT"
    if all(s[k]["mean"] > .01 and s[k]["low"] > 0
           for s in summaries.values() for k in ("near_edge", "near_far")):
        return "IMMEDIATE_SECOND_GLYPH_GAIN"
    if all(s[k]["low"] >= -.01 and s[k]["high"] <= .01
           for s in summaries.values() for k in ("near_edge", "far_edge")):
        return "SECOND_GLYPH_GAIN_WITHIN_MARGIN"
    return "UNRESOLVED"


def run(audit, read, budget):
    prepared = {view: assess(read(view), audit, budget) for view in base.VIEWS}
    results = {view: value[0] for view, value in prepared.items()}
    summaries = {}
    if all(r["support"]["passes"] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, i, budget)
    return dict(outcome=decision(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'second-glyph ending carry')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)

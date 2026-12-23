"""Grade only after four independently committed prediction-file digests are supplied."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from interior_custody_fetch import PRIVATE, ROOT

PUBLIC = ROOT / "results/feasibility/interior_sign"
MODELS = ["separated", "position", "adjacent", "copy", "contiguous"]


def required_file(path, sha):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Digest mismatch for {path.name}")
    return json.loads(data)


def root_label(roots):
    if roots == ["?"]:
        return "UNKNOWN"
    if len(roots) != 1:
        return "AMBIGUOUS"
    return roots[0]


def quantiles(x):
    return np.quantile(x, [0.025, 0.975], axis=0, method="inverted_cdf").tolist()


def endpoint(rows, outcome):
    if not rows:
        return {"n": 0}
    successes = np.array([r[outcome] for r in rows], dtype=int)
    result = {"n": len(rows), "correct": dict(zip(MODELS, successes.sum(axis=0).tolist()))}
    result["gain_pp"] = 100 * (result["correct"][MODELS[0]] - max(
        result["correct"][name] for name in MODELS[1:])) / len(rows)
    for group in ("chapter", "root"):
        clusters = defaultdict(list)
        for i,r in enumerate(rows):
            clusters[r[group]].append(i)
        n = len(clusters)
        cluster = {"n_groups": n}
        if n >= 2:
            aggregate = np.array([[len(ix), *successes[ix].sum(axis=0).tolist()]
                                  for _,ix in sorted(clusters.items())])
            rng = np.random.default_rng(417)
            # Same resampled complete clusters for every model and the chosen rival.
            block = []
            for _ in range(1000):
                totals = aggregate[rng.integers(0,n,size=n)].sum(axis=0)
                rates = totals[1:] / totals[0]
                block.append([*(100*rates), 100*(rates[0]-max(rates[1:]))])
            lo, hi = quantiles(block)
            cluster["accuracy_percent_95"] = {m: [lo[i],hi[i]] for i,m in enumerate(MODELS)}
            cluster["gain_pp_95"] = [lo[-1], hi[-1]]
        result[group] = cluster
    result["meets_primary"] = result["gain_pp"] >= 2 and all(
        result[group].get("gain_pp_95", [-100])[0] > 0 for group in ("chapter", "root"))
    return result


def grade(blind, key, pred):
    if set(pred) != {"rows"}:
        raise ValueError("Unexpected prediction wrapper")
    test = {r["id"]: r["word"] for r in blind["test"]}
    assert len(test) == len(pred["rows"]) == len(key["test"])
    assert {r["id"] for r in pred["rows"]} == set(test) == set(key["test"])
    train = {uid: root_label(r["root"]) for uid,r in key["train"].items()}
    known = set(train.values()) - {"AMBIGUOUS","UNKNOWN"}
    possibly = {v for r in key["train"].values() for v in r["root"] if v != "?"}
    classes, responses = Counter(), []
    strata = defaultdict(lambda: {m: Counter() for m in MODELS})
    for observation in pred["rows"]:
        uid = observation["id"]
        truth = key["test"][uid]
        root = root_label(truth["root"])
        label = ("known" if root in known else "only_ambiguous_training_annotation" if root in possibly
                 else root.lower() if root in ("AMBIGUOUS","UNKNOWN") else "unseen")
        classes[label] += 1
        r = {"root": root, "chapter": truth["chapter"], "sign": [], "donor": [], "class": label}
        assert set(observation["models"]) == set(MODELS)
        for model in MODELS:
            entry = observation["models"][model]
            sign, donor = entry["sign"], entry["donor"]
            assert sign is None or type(sign) is int
            assert donor is None or donor in train
            assert type(entry["tied"]) is bool
            assert not entry["tied"] or (sign is None and donor is None)
            hit = sign == truth["expected"]
            root_hit = label == "known" and train.get(donor) == root
            r["sign"].append(hit)
            r["donor"].append(root_hit)
            for k in [label, "all"]:
                counts = strata[k][model]
                counts.update({"sign_correct": int(hit), "sign_reported": int(sign is not None),
                               "donor_correct": int(root_hit), "donor_reported": int(donor is not None),
                               "tied_sign_votes": int(entry["tied"]), "n": 1})
        responses.append(r)
    visible = defaultdict(list)
    for uid,r in key["test"].items():
        visible[tuple(test[uid])].append(r["expected"])
    return {"corpus": key["corpus"], "control": key["control"],
            "distinct_held_chapters": len({r["chapter"] for r in responses}),
            "chapters_selected": len(key["chapters_held"]), "chapters_total": key["chapters_total"],
            "usable_slots": key["repository_slots_used"], "screening": key["exclusions"],
            "roots": classes, "changes": key["changes"], "n_train": len(train),
            "surface_variants_within_held_type": sum(
                r["distinct_source_spellings"] > 1 for r in key["test"].values()),
            "test_types_with_identical_visible_input_and_different_answer": sum(
                len(x) for x in visible.values() if len(set(x)) > 1),
            "raw_by_stratum": dict(strata), "sign": endpoint(responses, "sign"),
            "root": endpoint([r for r in responses if r["class"] == "known"], "donor")}


def synthetic_check():
    b = {"test": [{"id":"i", "word":[1,None,2]}, {"id":"j","word":[2,None,1]}]}
    k = {"corpus":"toy","control":False,"chapters_held":[1,2],"chapters_total":3,
         "repository_slots_used":8,"exclusions":{},"changes":{},
         "train":{"t":{"root":["A"]}},"test":{
             "i":{"root":["A"],"chapter":"A1","expected":3,"distinct_source_spellings":1},
             "j":{"root":["?"],"chapter":"B2","expected":4,"distinct_source_spellings":2}}}
    p = {"rows":[{"id":uid,"models":{name:{"sign":sign if i==0 else None,
                  "donor":"t" if i==0 else None,"tied":i!=0} for i,name in enumerate(MODELS)}}
                 for uid,sign in [("i",3),("j",4)]]}
    got = grade(b,k,p)
    assert got["sign"]["n"] == 2 and got["root"]["n"] == 1
    assert got["sign"]["chapter"]["gain_pp_95"] == [100,100]
    assert got["sign"]["meets_primary"] and not got["root"]["meets_primary"]
    assert got["raw_by_stratum"]["unknown"]["separated"]["donor_correct"] == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path,
                        help="Frozen JSON array of panel, project-relative path and sha256")
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    synthetic_check()
    if args.manifest is None:
        return
    registry = json.loads((PUBLIC / "custody_commitment.json").read_bytes())
    predictions = required_file(args.manifest, args.manifest_sha256)
    verified = {row["panel"]: required_file(ROOT / row["path"], row["sha256"]) for row in predictions}
    assert len(predictions) == 4 and set(verified) == {row["panel"] for row in registry["panels"]}
    report = {}
    for row in registry["panels"]:
        panel = row["panel"]
        blind = required_file(PUBLIC/"blind"/(panel+".json"), row["payload_sha256"])
        key = required_file(PRIVATE/(panel+".key.json"), row["key_sha256"])
        report[panel] = grade(blind,key,verified[panel])
    with (PUBLIC / "custodian_scores.json").open("x",encoding="utf8") as out:
        json.dump(report,out,ensure_ascii=True,indent=2)


if __name__ == "__main__":
    main()

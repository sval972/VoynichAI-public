"""Condition-by-condition r02 checks on invented material only."""
from copy import deepcopy
import json
import subprocess

import cv2
import numpy as np
import pytest

from tools import fuchs_art_r02 as pipeline
from tools import fuchs_transfer_r02 as producer
from tools.audit_fuchs_transfer_r02 import replay_grade


def reading(*tokens):
    return dict(boundary_uncertain=False, tokens=[{"written": w, "uncertainty": ""} for w in tokens])


def test_bar():
    a = reading("sãn.", "p.")
    for mark in ["\u0303", "\u0304", "\u0305"]:
        b = reading("sa" + mark + "n", "p")
        assert producer.print_agreement(a, b) == [("s", "a\u0304", "n"), ("p",)]
        assert producer.view(b"x"*32, {"f": a}) == producer.view(b"x"*32, {"f": b})
    assert producer.print_agreement(a, reading("san", "p")) == [None, ("p",)]
    b["boundary_uncertain"] = True
    assert producer.print_agreement(a, b) is None


def fixture():
    d = {"A": ["left", "u"], "B": ["right", "v"]}
    obs = {"art": {"A": "left", "B": "right"},
           "calls": {m: deepcopy(d) if m == "combined" else {"A": None, "B": None} for m in producer.READERS}}
    key = {"exposure": "clean", "terms": {"left": {"A": ["u"], "B": []}, "right": {"A": [], "B": ["v"]}},
           "picture": {r: {"status": "identified", "id": page, "single_unique": True, "single_cut_pages":[page], "excluded": []}
                       for r, page in obs["art"].items()}}
    return ({i: deepcopy(obs) for i in range(7)}, {i: deepcopy(key) for i in range(7)})


def checked(readings, keys):
    a, b = producer.grade(readings, keys), replay_grade(readings, keys)
    for field in ("advance", "wrong_art", "wrong_joint", "whole"):
        assert a[field] == b[field]
    for gid in keys:
        for m in producer.READERS:
            for field in ("arms", "lexical", "word_call_joint", "whole"):
                assert a["groups"][gid]["methods"][m][field] == b["groups"][gid][m][field]
    return a


@pytest.mark.parametrize("focus,other", [("A", "B"), ("B", "A")])
@pytest.mark.parametrize("word", [False, True])
def test_review_counterexample(focus, other, word):
    readings, keys = fixture()
    keys[0]["exposure"] = "uncertified"
    keys[1]["exposure"] = "exposed"
    assert checked(readings, keys)["whole"]["combined"] == 5
    keys[0]["picture"][focus] = dict(status="unknown", single_unique=False, excluded=[], single_cut_pages=[])
    page = keys[0]["picture"][other]["id"]
    readings[0]["art"] = {focus: page, other: None}
    keys[0]["terms"][page][focus] = ["eligible"]
    readings[0]["calls"]["combined"] = {focus: [page, "eligible"] if word else None, other: None}
    a = checked(readings, keys)
    assert a["wrong_joint"] == a["wrong_art"] == 1 and not a["advance"]
    keys[0]["picture"][other]["single_unique"] = False
    assert checked(readings, keys)["wrong_joint"] == 1
    keys[0]["picture"][other]["single_cut_pages"] = []
    assert checked(readings, keys)["wrong_joint"] == 0
    keys[0]["picture"][focus]["excluded"].append(page)
    assert checked(readings, keys)["wrong_joint"] == 1


def test_tie_and_early_stop():
    readings, keys = fixture()
    for group in readings.values():
        group["calls"]["shape"] = deepcopy(group["calls"]["combined"])
    assert not checked(readings, keys)["advance"]
    assert producer.grade(None, {i: {"exposure": "clean" if i < 4 else "uncertified"} for i in range(7)}) == {
        "status": "insufficient_clean", "advance": None}


def test_invented_images(tmp_path, monkeypatch):
    # Empty temporary repository commits only the invented hash receipts.
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    monkeypatch.chdir(tmp_path)
    def commit(name, raw):
        p = tmp_path/pipeline.GIT_RECEIPT/(name + ".json")
        pipeline.first(p, raw)
        subprocess.run(["git", "add", "--", str(p)], check=True)
        subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                        "commit", "-qm", "Synthetic commitment"], check=True)
        return subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    case, secret, folder = "fixture", b"x"*32, tmp_path/"private-run"
    rng = np.random.default_rng(431)
    examples = {i: cv2.imencode(".jpg", rng.integers(0, 256, size=(900, 760), dtype=np.uint8))[1].tobytes() for i in (1, 2, 3)}
    sources = [("a", "alpha", 1), ("a", "beta", 2), ("b", "tau", 2), ("b", "rho", 1), ("b", "omega", 3)]
    mapping = pipeline.prepare(folder, secret, sources, fetch=examples.__getitem__)
    flags = {h: v["canvas"] != 3 for h, v in mapping.items()}
    pipeline.masks(folder, flags)
    bindings = pipeline.manifest(folder)
    for h, v in bindings.items():
        if not v["keep"]:
            assert np.all(cv2.imread(str(folder/v["side"]/(h+".png")), 0) == 255)
    mask = dict(nonce="invented", bindings=bindings)
    maskrev = commit(case+"-masks", pipeline.commitment(case, mask))
    pipeline.matrix(folder, case, maskrev, mask)
    matrix_path = folder/"locked_image_scores.json"
    original_matrix = matrix_path.read_bytes()
    matrixrev = commit(case+"-matrix", pipeline.commitment(case, {
        "matrix":pipeline.sha(original_matrix), "bindings":pipeline.sha(pipeline.dump(bindings))}))
    roles = {"B": "alpha", "A": "beta"}
    pages = {"tau": reading("men\u0305le."), "rho": reading("weible"), "omega": reading("x")}
    original = {}
    for name in ("input", "print1", "print2", "print_key", "art_original", "art_key", "roster"):
        content = dict(pages=pages) if name == "input" else dict(bindings=bindings, roles=roles) if name == "roster" else {"invented":name}
        original[name] = folder/"private"/(name+"-original.json")
        pipeline.first(original[name], pipeline.dump(content))
    originals = {g: original for g in [case, "g1", "g2", "g3", "g4", "g5", "g6"]}
    grades = dict(nonce="invented", groups={g: pipeline.grade_manifest(p) for g,p in originals.items()})
    with pytest.raises(subprocess.CalledProcessError):
        pipeline.bridge(folder, case, maskrev, grades, originals, secret, roles, pages, matrixrev)
    rev = commit("all-grades", pipeline.commitment("all-grades", grades))
    matrix_path.write_bytes(original_matrix+b" ")
    with pytest.raises(ValueError, match="seal differs"):
        pipeline.bridge(folder, case, rev, grades, originals, secret, roles, pages, matrixrev)
    matrix_path.write_bytes(original_matrix)
    result = pipeline.bridge(folder, case, rev, grades, originals, secret, roles, pages, matrixrev)
    assert all(result["calls"]["combined"].values())
    original["art_key"].write_bytes(b"substitution")
    with pytest.raises(ValueError, match="changed grade"):
        pipeline.bridge(folder, case, rev, grades, originals, secret, roles, pages, matrixrev)

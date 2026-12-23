"""Generated-only cross-checks. Imports no catalog, mask, seed or challenge file."""
from itertools import permutations, product
import unittest

import numpy as np

from tools import audit_e2388 as audit
from tools import audit_e2388_source as source
from experiments.E2388_r02 import core, decision, generator, operate, worker


def fixture():
    rows = [
        ["GEN","GEN","GEN.18.3",["xq","acd"]],
        ["GEN","GEN","GEN.18.8",["fkb","cde"]],
        ["PS","BNF774","ps1",["ime","t"]],
        ["PS","BNF765","ps1",["ime"]],
        ["EXO","EXO","EXO.1.6",["sss","ssa"]],
    ]
    return rows, [audit.Document.make(*r) for r in rows]


def tables():
    rng = np.random.default_rng(342)
    arrs = [rng.integers(1,100,(23,)*k) for k in [1,2,3]]
    return [np.log2(a/a.sum(axis=-1,keepdims=True)) for a in arrs]


class CheckIndependentReplay(unittest.TestCase):
    def test_fit(self):
        lines = [list(x) for x in ["aaacde","eeedfc","aceae","acdcfa","dedda"]]
        self.assertEqual(audit.fit(lines, tables()), dict(a="d",c="b",d="n",e="t",f="a"))
        lines[1][2] = None
        self.assertEqual(audit.fit(lines, tables()), core.keyfit(lines, tables()))
        flat = [np.zeros((23,)*k) for k in [1,2,3]]
        self.assertEqual(audit.fit(lines, flat), core.keyfit(lines, flat))

    def test_projection_exhaustive(self):
        # For each differing-sign or repeated-sign toy prefix, try every actual
        # assignment of one or two sign handles, independent of both readers.
        for size in range(1,4):
            for piece in map("".join,product("fskbyi",repeat=size)):
                for pref in set("".join(p) for p in product("ax", repeat=size)):
                    handles = list(dict.fromkeys(pref))
                    masks = [0]*(len(handles)+1)
                    any_valid = False
                    for image in permutations(audit.ALPHA,len(handles)):
                        key = dict(zip(handles,image))
                        if not all(key[s] in audit.OUTPUT[c] for c,s in zip(piece,pref)):
                            continue
                        any_valid = True
                        for j,c in enumerate(image):
                            masks[j] |= sum(audit.BITS[t] for t in audit.READ[c])
                        for t in audit.ALPHA:
                            if set(audit.OUTPUT[t]) - set(image):
                                masks[-1] |= audit.BITS[t]
                    expected = tuple(masks) if any_valid else None
                    self.assertEqual(audit.possible_images(piece, audit.signature(pref)), expected)

    def test_search_and_veto(self):
        rows, corpus = fixture()
        ident = {s:s for s in audit.ALPHA}
        for prefix in ["", "qy", "fkb", "bb", "st", "ime", "xq", "ss", "ssa"]:
            for key in [ident, {"s":"s","b":"b"}, None]:
                for n in [0,1,3]:
                    obs = audit.forecast(corpus,prefix,n,key)
                    actual = worker.predict(worker.parse_catalog(rows),{"b":{"t":dict(prefix=prefix,future_slots=n)}},
                                            None if key is None else {"b":key})["b"]["t"]
                    actual["word_spans"] = [list(p) for p in actual["word_spans"]]
                    self.assertEqual(obs, actual)
        hit = audit.forecast(corpus,"xq",3,ident)
        self.assertTrue(audit.declare(hit,"acd")["accepted"])
        self.assertEqual(hit["word_spans"], [[0,3]])
        mirror = audit.forecast(corpus,"ime",1,ident)
        self.assertIsNone(mirror["location"])
        self.assertEqual(mirror["address"],"PS/ps1")
        self.assertEqual(mirror["letters"],[None])
        self.assertFalse(audit.declare(hit, "aci")["accepted"])

    def test_overlap(self):
        _, docs = fixture()
        loc = ["GEN","GEN/GEN.18.3",0]
        self.assertEqual(audit.flags("xq", loc, docs, ["qq","xq"], ["xx"]),
                         dict(in_aquinas=True,in_virgil=False,in_fit=False,library_elsewhere=False))
        self.assertTrue(audit.flags("ime", ["BNF774","PS/ps1",0], docs, ["",""], [])["library_elsewhere"])
        self.assertTrue(audit.flags("sss", ["EXO","EXO/EXO.1.6",0], docs, ["",""], [])["library_elsewhere"])
        self.assertEqual(set(audit.flags("",None,docs,["",""]).values()), {False})
        self.assertIsNone(audit.flags("a",loc,docs,["",""])["in_fit"])

    def test_complete_in_memory_replay(self):
        import json
        rows, _ = fixture()
        refs = ["ff","xt"]
        fit_lines = [list(x) for x in ["aaacde","eeedfc","aceae","acdcfa","dedda"]]
        inventory = {s:s for s in audit.ALPHA}
        inp = {"p":("xq","acd","present"), "a":("xq","acd","absent"),
               "w":("ime","c","wrong"), "r":("","aaa","artificial")}
        train,keys,offers,future,truth,oracle = {},{},{},{},{},{}
        for block in ["B1","B2"]:
            train[block] = fit_lines
            keys[block] = core.keyfit(fit_lines,tables())
            oracle[block] = inventory
            future[block] = {oid:held for oid,(_,held,_) in inp.items()}
            offers[block] = {oid:dict(prefix=p,future_slots=len(h)) for oid,(p,h,_) in inp.items()}
            truth[block] = {}
            for oid,(p,held,kind) in inp.items():
                loc = ["GEN","GEN/GEN.18.3",0] if kind == "present" else None
                truth[block][oid] = dict(book=block,kind=kind,address=loc[1] if loc else None,
                                         location=loc,plaintext_stretch=p+held,truth=held,
                                         flags=decision.overlap_flags(p+held,refs,[],worker.parse_catalog(rows),tuple(loc) if loc else None),
                                         spans=[[0,3]] if loc else [])
        preds = {m:worker.predict(worker.parse_catalog(rows),offers,k) for m,k in
                 [("fitted",keys),("prefix_only",None),("oracle",oracle)]}
        decl = {m:worker.declare(x,future) for m,x in preds.items()}
        # Round-trip as in the ten recorded stages.
        preds, decl = json.loads(json.dumps([preds,decl]))
        grade = operate.compute_grade(truth,preds,decl)
        history = dict(train=dict(fit_lines=train), fit=keys, prefix=offers, future=future,
                       predictions=preds, decisions=decl, grade=grade, answers=dict(
                           key=oracle,truth=truth,oracle_predictions=preds["oracle"],oracle_decisions=decl["oracle"]))
        got = audit.replay(history,rows,tables(),refs,{"B1":[],"B2":[]})
        self.assertEqual(got["differences"], [])
        self.assertEqual(got["checks"]["predictions"],24)
        self.assertEqual(got["blocks"]["B1"]["oracle_only_false"],["a"])
        self.assertFalse(got["blocks"]["B1"]["advance"])
        history["grade"]["B1"]["decision"]["advance"] = True
        perturbed = audit.replay(history,rows,tables(),refs)
        self.assertEqual([v["check"] for v in perturbed["differences"]], ["block_grade"])

    def test_single_toy_source_construction(self):
        # A public constant for this generated fixture; no call to an entropy source.
        seed = bytes(range(32))
        abc = audit.ALPHA
        pool = []
        for i in range(720):
            w = ["GEN","EXO","LEV"][i%3]
            ch = 12 if i<420 else 18
            code = "".join(abc[i//(23**j)%23] for j in range(3))
            pool.append((w,f"{w}.{ch}.{i}",["bka","al"+code+"ffy","qpecydaxy"]))
        catalog_rows = [[w,w,a,words] for w,a,words in pool if w!="LEV"]
        priors = [dict(family="present_gen",address="already."+str(i),
                       mask=dict(mask="011111011",start=1,length=5)) for i in range(24)]
        gm = [dict(split="train",mask="111011101") for _ in range(127)]
        weights = np.ones((23,23,23))
        refs = ["abbc","zxy"]
        original = generator.build(seed,[core.Passage(*p) for p in pool],priors,gm,refs,
                                   weights,worker.parse_catalog(catalog_rows))
        import json
        phases = json.loads(json.dumps(original))
        result = source.verify(seed,pool,priors,gm,refs,weights,catalog_rows,phases)
        self.assertEqual(result["differences"],{})
        self.assertEqual(result["checks"]["selected_fit_overlap"],192)
        block = next(iter(phases["truth"]))
        record = next(iter(phases["truth"][block].values()))
        record["flags"]["in_fit"] = not record["flags"]["in_fit"]
        bad = source.verify(seed,pool,priors,gm,refs,weights,catalog_rows,phases)
        self.assertEqual(bad["differences"],{"truth":1,"selected_fit_overlap":1,"phase_commitment":1})


if __name__ == "__main__":
    unittest.main()

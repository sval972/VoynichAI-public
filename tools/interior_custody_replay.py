"""Independent direct tally of the digest-committed signs and annotated donor roots."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "results/feasibility/interior_sign"
MANIFEST = "c1b9c2159a4aa97c4c70049fec256d29013cfb5f825e78edce22cb7b426bbda1"


def checked(path, expected):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    return json.loads(raw)


def margins(words):
    pairs = Counter()
    lengths = Counter()
    singles = Counter()
    for w in words:
        lengths[len(w)] += 1
        singles.update((len(w), i, c) for i,c in enumerate(w))
        pairs.update((len(w), i, w[i], w[i+1]) for i in range(len(w)-1))
    return lengths, singles, pairs


def main():
    results = json.loads((PUBLIC/"custodian_scores.json").read_bytes())
    bindings = {row["panel"]: row for row in
                json.loads((PUBLIC/"custody_commitment.json").read_bytes())["panels"]}
    manifest = checked(PUBLIC/"prediction_manifest.json", MANIFEST)
    secret = (ROOT/"tmp/interior_custody/secret.bin").read_bytes()
    panel_margins = {}
    verified = {}
    for record in manifest:
        panel = record["panel"]
        chain = bindings[panel]
        private = ROOT/"tmp/interior_custody"/(panel+".key.json")
        hidden = checked(private,chain["key_sha256"])
        blind = checked(PUBLIC/"blind"/(panel+".json"),chain["payload_sha256"])
        preds = checked(ROOT/record["path"],record["sha256"])["rows"]
        byid = {p["id"]:p["models"] for p in preds}
        assert set(byid) == {p["id"] for p in blind["test"]} == set(hidden["test"])
        accountable = {}
        for uid, donor in hidden["train"].items():
            roots = donor["root"]
            if len(roots)==1 and roots[0] != "?":
                accountable[uid] = roots[0]
        familiar = set(accountable.values())
        held = hidden["test"]
        known = {uid:r["root"][0] for uid,r in held.items()
                 if len(r["root"])==1 and r["root"][0] in familiar}
        published = results[panel]
        assert (len(held),len(known)) == (published["sign"]["n"],published["root"]["n"])
        for model in published["sign"]["correct"]:
            sign = sum(byid[uid][model]["sign"] == r["expected"] for uid,r in held.items())
            valid_donors = sum(accountable.get(byid[uid][model]["donor"]) == root for uid,root in known.items())
            responded = sum(byid[uid][model]["sign"] is not None for uid in held)
            assert sign == published["sign"]["correct"][model]
            assert valid_donors == published["root"]["correct"][model]
            assert responded == published["raw_by_stratum"]["all"][model]["sign_reported"]
        # Compare positions in the two independently renamed alphabets after undoing
        # their precommitted opaque sign maps. Each held word is first restored from
        # its independently stored key. No estimator sees this operation.
        import hmac
        def rank(letter):
            parts=[hidden["corpus"], hidden["control"], "sign", letter]
            b=json.dumps(parts,ensure_ascii=True,separators=(",",":")).encode()
            return hmac.new(secret,b,hashlib.sha256).digest()

        # Recover the sign repertoire independently from the source's actual forms.
        if hidden["corpus"] == "syrnt":
            text = (ROOT/"tmp/interior_custody/sources/word.tf").read_text(encoding="utf8")
            alph = sorted({c for w in text.split("\n\n",1)[1].splitlines() if w.isalpha() for c in w}, key=rank)
        else:
            text = (ROOT/"tmp/interior_custody/sources/qac.txt").read_text(encoding="utf-8-sig")
            raw = ''.join(line.split("\t")[1] for line in text.splitlines() if line.startswith("("))
            base = set("'AbptvjHxd*rzs$SDTZEgfqklmnhwYy")
            alph = sorted(set(raw.translate(str.maketrans({"{":"A",">":"A","<":"A","}":"y","&":"w"}))) & base,key=rank)
        for split in ["train","test"]:
            source = []
            for row in blind[split]:
                letters = list(row["word"])
                if split == "test":
                    assert letters.count(None) == 1
                    letters[letters.index(None)] = hidden["test"][row["id"]]["expected"]
                source.append(tuple(alph[i] for i in letters))
            assert len(source) == len(set(source))
            panel_margins[hidden["corpus"],hidden["control"],split] = margins(source)
        verified[panel] = {"n_words":len(held),"known_root_denominator":len(known),
                           "model_tallies_and_coverage_verified":5}
    for corpus in ["qac","syrnt"]:
        for split in ["train","test"]:
            assert panel_margins[corpus,False,split] == panel_margins[corpus,True,split]
    report = {"prediction_manifest_sha256":MANIFEST,"panels":verified,
              "distinctness_full_length_position_unigram_bigram_margins_replayed":True}
    path = PUBLIC/"custodian_replay.json"
    data = (json.dumps(report,indent=2)+"\n").encode()
    if path.exists():
        assert path.read_bytes()==data
    else:
        path.write_bytes(data)


if __name__ == "__main__":
    main()

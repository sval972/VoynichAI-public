"""Check letter-cycle transitions at Schenkl's independently marked Cento joins."""
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "literature/raw/PROBA_380_414"
WORKS = {"A": DATA.parent / "HISTORICAL_DEFECTS/vergil.xml",
         "E": DATA / "phi001.xml", "G": DATA / "phi002.xml"}
# Aeneid, Eclogues, Georgics. Slash separates alternative source lines.
REFERENCES = """
A1.223 A6.745
A6.102
A9.311 A6.730/A6.648
A7.384 A3.502
A7.812
A7.814/A5.529 A7.813
A7.813 A5.648
A5.649
A7.68 G1.432
A8.610
A6.46 A7.602/A9.279
A9.280 E5.49
E5.49 A10.176
A6.690
A2.283 A8.514
A2.790/A6.628/A7.323/A7.471/A8.541/A10.633/A12.81/A12.441 G1.272
A9.817
A3.557 A5.213
A4.702 A8.238
A5.217
A6.305
G1.385
A10.466 A2.372
A1.664
A11.155 A10.507
E8.11 A11.559
A7.97 A7.100
A7.101 A3.178
A7.100 A7.101
A6.851 A2.797
A1.722
G1.41 E8.24/G1.94/G3.136/G3.523/A10.322/A11.732
G1.42
A4.238
A4.239 A1.504
""".strip().splitlines()


def words(text):
    text = text.lower().translate(str.maketrans({"v": "u", "j": "i", "æ": "ae"}))
    return re.findall(r"[a-z]+", text)


def body(node):
    tag = node.tag.split("}")[-1]
    if tag == "note":
        return ""
    if tag == "choice":
        return body(node[-1])
    return (node.text or "") + "".join(body(c) + (c.tail or "") for c in node)


def catalog():
    lines, uncertain = {}, {}
    for work, path in WORKS.items():
        e_count = 0
        uncertain[work] = []
        for book in ET.parse(path).findall(".//{*}div[@type='textpart']"):
            for line in book.findall(".//{*}l"):
                ref = work + book.attrib["n"] + "." + line.attrib["n"]
                tokens = words(body(line))
                assert ref not in lines
                lines[ref] = e_count, tokens
                n = "".join(tokens).count("e")
                risky = line.findall(".//{*}del") or line.findall(".//{*}choice")
                if risky or line.find(".//{*}gap") is not None:
                    uncertain[work].append((e_count, e_count + n, ref))
                e_count += n
    return lines, uncertain


def pieces():
    lines = {int(x.get("n")): x for x in ET.parse(DATA / "proba.xml").findall(".//{*}l")
             if x.get("n", "").isdigit()}
    for n, references in enumerate(REFERENCES, 380):
        chunks = re.split(r"\sI\s", body(lines[n]))
        for i, (text, refs) in enumerate(zip(chunks, references.split(), strict=True)):
            yield f"{n}{'ab'[i]}", words(text), refs.split("/")


# The first named reading on either side is the edited text. Keep adaptations
# explicit rather than searching for the best matching words in Virgil.
SOURCE_WORD = {
    "383a": {"graditur": "agitur"}, "384a": {"illum": "illam"},
    "387a": {"uultus": "uoltus", "est": ""},
    "394a": {"expectate": "exspectate"},
    "397a": {"exultantque": "exsultantque", "ac": "atque"},
    "398a": {"astitit": "adstitit"}, "399a": {"celeris": "celeres"},
    "402b": {"conpellat": "compellat"}, "405a": {"desinet": "desinam"},
    "408b": {"uidebis": "uidebunt"}, "411b": {"inertes": "inertis"},
    "412a": {"adgredere": "ingredere"},
}
# Conservative fragment-level veto if a printed alternative alters the
# sequence of copied e's, is damaged, or has a competing source attribution.
UNCERTAIN = {
    "381a": "Et/ut", "382b": "marginal alternative and caelestis/celestis",
    "383a": "per omitted", "384a": "que supralinear", "385a": "marginal haesere",
    "387a": "est added and sometimes omitted", "388a": "uates/uatis",
    "388b": "namquis and auetur variants", "389a": "egelido/gelido",
    "390a": "ecce/ait", "390b": "alternative Aeneid source",
    "392b": "calili with erasure", "394a": "expectata and tuis variants",
    "395a": "eight possible Aeneid positions", "396a": "ac/et",
    "397a": "ac/atque or et", "398a": "super/supra",
    "399a": "celeris/celeres and celerique variant", "400a": "omnis/omnes",
    "402b": "damaged amicis in P", "404b": "magne/magnum",
    "405a": "desinet/desinit/desinam", "406b": "qua/quae",
    "407b": "laetus/latus", "411b": "alternative works and spelling",
}


def locate(label, tokens, refs, lines):
    ref = refs[0]
    start, donor = lines[ref]
    replacements = SOURCE_WORD.get(label, {})
    mapped = [replacements.get(w, w) for w in tokens]
    target = [w for w in mapped if w]
    starts = [i for i in range(len(donor)) if donor[i:i+len(target)] == target]
    assert len(starts) == 1, (label, ref, target)
    i = starts[0]
    # Anchor an e only if the corresponding word preserves its e-count.
    # Where a word acquired/lost e, leave any affected endpoint unassigned.
    seen = start + "".join(donor[:i]).count("e")
    anchors = []
    for original, source in zip(tokens, mapped, strict=True):
        count = original.count("e")
        n = source.count("e")
        anchors.extend(range(seen+1, seen+n+1) if n == count else [None]*count)
        seen += n
    return dict(id=label, references=refs, word_start=i, word_end=i+len(target),
                donor_words=len(donor), e_count=len(anchors),
                first=anchors[0] if anchors else None, last=anchors[-1] if anchors else None,
                caveat=UNCERTAIN.get(label))


def relation(left, right, uncertain):
    a, b = left["references"][0], right["references"][0]
    x, y = left["last"], right["first"]
    same_book = a.split(".")[0] == b.split(".")[0]
    adjacent = (same_book and left["word_end"] == left["donor_words"]
                and right["word_start"] == 0 and int(b.split(".")[1]) == int(a.split(".")[1])+1)
    boundary = "within verse" if left["id"][:3] == right["id"][:3] else "between verses"
    result = dict(edge=f"{left['id']}-{right['id']}", boundary=boundary, same_book=same_book,
                  same_work=a[0] == b[0], continuous_edited_source=adjacent, source_delta=None)
    if x is None or y is None:
        edited = "unresolved anchor"
    elif a[0] != b[0]:
        edited = "different works"
    else:
        d = (y-x) % 3
        assert all(((phase+y) % 3 != (phase+x+1) % 3) == (d != 1) for phase in range(3))
        result["source_delta"] = d
        edited = "different" if d != 1 else "same"
    lo, hi = sorted((x or 0, y or 0))
    flagged = [] if edited not in {"different", "same"} else [
        ref for start, end, ref in uncertain[a[0]] if lo <= end and start < hi]
    result.update(edited=edited, intervening_editorial_flags=flagged)
    if left["caveat"] or right["caveat"]:
        result["conservative"] = "fragment variants or attribution"
    elif flagged:
        result["conservative"] = "intervening editorial uncertainty"
    else:
        result["conservative"] = edited
    return result


def main():
    lines, uncertain = catalog()
    fragments = [locate(label, tokens, refs, lines) for label, tokens, refs in pieces()]
    edges = [relation(a, b, uncertain) for a, b in zip(fragments, fragments[1:])]
    for scope, panel in (("all", edges), ("internal", [e for e in edges if e["boundary"]=="within verse"]),
                         ("same book", [e for e in edges if e["same_book"]])):
        print(scope, len(panel), Counter(e["edited"] for e in panel), Counter(e["conservative"] for e in panel))
    out = ROOT / "results/source_audits/20261201_proba_cycle.json"
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(json.dumps(dict(fragments=fragments, edges=edges), indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()

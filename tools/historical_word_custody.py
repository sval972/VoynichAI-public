"""Source-side metadata inventory. Running this module draws no challenge and emits no word keys."""
import csv
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree

from seabor_calibration import digest, write_once

BASE = Path("tmp")
RESULT = Path("results/feasibility/fresh_words_20261130")
SEA, IE, KES = (BASE / name for name in ("seabor_v11", "iecor_v12", "kessler_v11"))
TAG = dict(ALB="Albanian", ENG="English", FRE="French", GER="German", HAW="Hawaiian",
           LAT="Latin", NAV="Navajo", TUR="Turkish")
MIN_FIT, N_HELD = 11, 7


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load(path):
    return json.loads(path.read_bytes())


def params(base):
    return {r["ID"]: r["Concepticon_ID"] for r in rows(base / "cldf/parameters.csv")}


def langs(base):
    return {r["ID"]: r for r in rows(base / "cldf/languages.csv")}


def exposure():
    """Reconcile all previous fit, threshold-setting and held forms, including rival lists."""
    full = load(BASE / "fullform_20261130/key.json")
    old = load(BASE / "seabor_custody/key.json")
    meta = load(Path("results/feasibility/fullform_20261130/support.json"))["languages"]
    glottos = {r["Glottocode"] for r in meta.values()}
    concepts, classes = set(), set()
    for panel in full.values():
        for concept, cls in panel["words"].values():
            concepts.add(concept)
            classes.add(cls)
    sea_languages, concept_ids = langs(SEA), set(params(SEA).values())
    for panel_id, panel in old.items():
        recovered = set()
        for lang in panel["languages"].values():
            glottos.add(sea_languages[lang]["Glottocode"])
            for concept in concept_ids:
                word = digest("word", panel_id, lang, concept)[:24]
                if word in panel["sets"]:
                    recovered.add(word)
                    concepts.add(concept)
                    classes.add("seabor_v11:" + panel["sets"][word])
        assert recovered == set(panel["sets"])
    return glottos, concepts, classes


def ie_guard(old_classes):
    """Crosswalk a Kessler language and concept to *its* IE-CoR classes, never to all IE forms of that meaning."""
    classes = {r["id"]: r for r in rows(IE / "raw/cognateclass.csv")}
    meanings = params(IE)
    languages = langs(IE)
    form_index = {r["ID"]:(languages[r["Language_ID"]]["Glottocode"],meanings[r["Parameter_ID"]])
                  for r in rows(IE/"cldf/forms.csv")}
    own_tokens, used_tokens = defaultdict(set),set()
    for r in rows(IE/"cldf/cognates.csv"):
        c = r["Cognateset_ID"]
        key = form_index[r["Form_ID"]]
        tokens = [("class",c)]
        if classes[c]["supersetid"]:
            tokens.append(("superset",classes[c]["supersetid"]))
        for token in tokens:
            own_tokens[key].add(token)
            if "iecor_v12:"+c in old_classes:
                used_tokens.add(token)
    return {key:frozenset(tokens) for key,tokens in own_tokens.items() if not (tokens & used_tokens)}


@dataclass(frozen=True)
class Entry:
    signs: tuple
    cognate: str
    probable: frozenset = frozenset()
    roots: frozenset = frozenset()


def seabor(old_classes):
    base = SEA / "cldf"
    meanings = params(SEA)
    loans = {r["Target_Form_ID"] for r in rows(base / "borrowings.csv") if r["ID"].startswith("expert-")}
    expert = defaultdict(set)
    dubious = set()
    for r in rows(base / "cognates.csv"):
        if r["Cognate_Detection_Method"] == "expert":
            expert[r["Form_ID"]].add(r["Cognateset_ID"])
            if r["Doubt"] != "false":
                dubious.add(r["Form_ID"])
    opts, by_key = defaultdict(list), defaultdict(set)
    for r in rows(base / "forms.csv"):
        lang, c, fid = r["Language_ID"], meanings[r["Parameter_ID"]], r["ID"]
        s = tuple(r["Segments"].split())
        by_key["form",lang,s].add(c)
        for cls in expert[fid]:
            by_key["class",cls].add(c)
        if (not c or not s or fid in dubious or fid in loans or r["Loan"] == "true" or len(expert[fid]) != 1
                or any(t in {"+","_","#","?","Ø"} or "/" in t for t in s)):
            continue
        cls = next(iter(expert[fid]))
        if "seabor_v11:" + cls not in old_classes:
            opts[lang,c].append(Entry(s,cls))
    return {(l,c): vs[0] for (l,c),vs in opts.items() if len(vs)==1
            and len(by_key["class",vs[0].cognate])==1 and len(by_key["form",l,vs[0].signs])==1}


def kessler():
    concepts = {r["Name"]:r["Concepticon_ID"] for r in rows(KES/"cldf/parameters.csv")}
    classes = {r["Form_ID"]:r["Cognateset_ID"] for r in rows(KES/"cldf/cognates.csv")
               if r["Cognate_Detection_Method"]=="expert" and r["Doubt"]=="false"}
    par = params(KES)
    forms = {(r["Language_ID"],par[r["Parameter_ID"]]):(r["Loan"],classes[r["ID"]],r["Value"])
             for r in rows(KES/"cldf/forms.csv")}
    by_key, found = defaultdict(set), {}
    tree = ElementTree.parse(KES/"raw/comparanda.xml")
    for node in tree.findall(".//CONCEPT"):
        c = concepts[node.get("ID")]
        for tag,lang in TAG.items():
            item = node.find(tag)
            full = tuple(item.find("WORD").get("PHON").split())
            stem = tuple(item.find("STEM").get("PHON").split())
            root = tuple(item.find("ROOT").get("PHON").split())
            loan, cls, value = forms[lang,c]
            assert item.get("ORTH") == value
            keys = (("word",lang,full),("stem",lang,stem),("root",lang,root),("class",cls))
            for key in keys:
                by_key[key].add(c)
            if (not all((full,stem,root)) or loan!="false" or item.get("LOAN")!="no"
                    or item.get("COGN_POSS") or item.get("BASE") or item.get("DERIVED")!="no"
                    or item.get("MOTIV")!="no" or any("?" in s or "/" in s for s in full)):
                continue
            probable = frozenset(TAG[t.upper()] for t in item.get("COGN_PROB","").split(",") if t)
            found[lang,c] = Entry(full,cls,probable),keys
    return {idx:w for idx,(w,ks) in found.items() if all(len(by_key[k])==1 for k in ks)}


def quartet_candidates(collection, words, allowed, old_languages):
    language = langs(collection)
    language = {l:r for l,r in language.items() if r["Glottocode"] and r["Glottocode"] not in old_languages}
    vcs = {l:{c for who,c in words if who==l and c in allowed} for l in language}
    for q,r in combinations(sorted(language),2):
        fam = language[q]["Family"]
        if fam != language[r]["Family"] or language[q]["Glottocode"] == language[r]["Glottocode"]:
            continue
        # Prefer scientifically interpretable sister varieties over a direct ancestor/descendant pair.
        if collection==KES and "Latin" in (q,r):
            continue
        wrong = [f for f in language if language[f]["Family"]!=fam]
        for a,b in combinations(sorted(wrong),2):
            if len({language[x]["Glottocode"] for x in (q,r,a,b)}) != 4:
                continue
            common = vcs[q] & vcs[r] & vcs[a] & vcs[b]
            hits, missing = set(),set()
            for c in common:
                u,v = words[q,c],words[r,c]
                match = u.cognate==v.cognate
                if collection==KES and ((r in u.probable)!=match or (q in v.probable)!=match):
                    continue
                # Never call a known cross-family expert match a wrong word.
                if {u.cognate,v.cognate} & {words[a,c].cognate,words[b,c].cognate}:
                    continue
                (hits if match else missing).add(c)
            # One meaning per known cross-meaning IE root in the quartet. Omit all
            # conflicting meanings instead of choosing an easier form.
            if collection == KES:
                by_root = defaultdict(set)
                for c in hits | missing:
                    for x in (q,r):
                        for root in words[x,c].roots:
                            by_root[root].add(c)
                collisions = {c for meanings in by_root.values() if len(meanings)>1 for c in meanings}
                hits -= collisions
                missing -= collisions
            if len(hits)+len(missing)>=MIN_FIT+N_HELD and len(hits)>=5 and len(missing)>=2:
                yield (q,r,a,b), hits, missing


def candidate_universe():
    old_l,old_m,old_c = exposure()
    clean_ie = ie_guard(old_c)
    sw,kw = seabor(old_c),kessler()
    klangs = langs(KES)
    kw = {(l,c):Entry(v.signs,v.cognate,v.probable,clean_ie.get((klangs[l]["Glottocode"],c),frozenset()))
          for (l,c),v in kw.items() if klangs[l]["Family"]!="Indo-European"
          or (klangs[l]["Glottocode"],c) in clean_ie}
    qs, qk = [list(quartet_candidates(collection,words,
                    {c for _,c in words}-old_m,old_l))
              for collection,words in ((SEA,sw),(KES,kw))]
    # Preserve whole source-side eligible pools. Kessler's pool omits every eligible
    # concept of the paired SEABOR quartet, including meanings not eventually drawn.
    compatible = []
    for i,(_,hs,ms) in enumerate(qs):
        occupied = hs | ms
        for j,(_,hk,mk) in enumerate(qk):
            h, m = hk-occupied,mk-occupied
            if len(h)>=5 and len(m)>=2 and len(h)+len(m)>=MIN_FIT+N_HELD:
                compatible.append((i,j))
    return (sw,kw),(qs,qk),compatible


def inventory():
    _,panels,compatible = candidate_universe()
    old_l,old_m,old_c = exposure()
    stats = {}
    for idx,(source,block) in enumerate(zip((SEA,KES),panels,strict=True)):
        supported = {p[idx] for p in compatible}
        lang = langs(source)
        used_groups = [block[i] for i in supported]
        stats[source.name]={
            "before_cross_block_matching":len(block),
            "eligible_orderless_quartets_in_compatible_pairs":len(supported),
            "distinct_genuine_pairs":len({ls[:2] for ls,_,_ in used_groups}),
            "distinct_glottocodes":len({lang[l]["Glottocode"] for ls,_,_ in used_groups for l in ls}),
            "quartets_with_foils_from_different_families":sum(lang[x[2]]["Family"]!=lang[x[3]]["Family"]
                                                              for x,_,_ in used_groups)}
    distributions=[[],[]]
    for i,j in compatible:
        _,a,b = panels[0][i]
        _,c,d = panels[1][j]
        occupied=a|b
        distributions[0].append((len(a),len(b)))
        distributions[1].append((len(c-occupied),len(d-occupied)))
    for source,distribution in zip((SEA,KES),distributions,strict=True):
        for label, values in (("total",[a+b for a,b in distribution]),("cognates",[a for a,b in distribution]),
                              ("noncognates",[b for a,b in distribution])):
            stats[source.name][label+"_range_in_compatible_fresh_pools"]=(
                [min(values),max(values)] if values else [])
    return dict(collections=stats,compatible_quartet_pairs=len(compatible),prior_glottocodes=len(old_l),
                prior_meanings=len(old_m),prior_classes=len(old_c),minimum_fit=MIN_FIT,held_size=N_HELD,
                held_cognate_opportunities=5,held_unavailable=2,shared_concepts_across_blocks=0,
                real_challenge_drawn=False)


if __name__=="__main__":
    write_once(RESULT/"support.json",inventory())

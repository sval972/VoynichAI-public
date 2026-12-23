"""Match documented Greek plate names to candidate article openings, without using ratings."""
from collections import defaultdict
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from src.statistics.campaign_generators import ROOT

BASE = ROOT/"literature/raw/MARGIN_COLUMN"
NS = "{http://www.tei-c.org/ns/1.0}"
GREEK = dict(zip("αβγδεζηθικλμνξοπρστυφχψως", 
                 "a b g d e z e th i k l m n x o p r s t u ph kh ps o s".split(), strict=True))
PLATES = {"d_erebinthos":"erebinthos", "d_euzomon":"euzomon", "d_bolbos":"bolbos",
          "d_cannabis":"kannabis", "d_apsinthion":"apsinthion", "d_glycyrrhiza":"glukurizon",
          "d_anethon":"anethon", "d_eleoselinon":"eleoselinon", "d_bryonia":"bruonia",
          "d_bromos":"bromos", "d_arkeuthis":"arkeuthis", "d_bliton":"bliton",
          "d_andrakhne":"andrakhne", "d_glekhon":"glekhon", "d_elumos":"elumos"}


def prose(element):
    if element.tag == NS+"note":
        return ""
    return (element.text or "")+"".join(
        ("" if e.get("subtype") in ("chapter","book") else prose(e))+(e.tail or "")
        for e in element)


def tokens(text):
    clean = "".join(c for c in unicodedata.normalize("NFD",text.lower()) if not unicodedata.combining(c))
    return ["".join(GREEK[c] for c in w) for w in re.findall("[α-ω]+",clean)]


def matches():
    root = ET.parse(BASE/"dioscorides_wellmann.xml")
    found = defaultdict(list)
    for book in root.iterfind(".//"+NS+"div[@subtype='book']"):
        for ch in book.iterfind(".//"+NS+"div[@subtype='chapter']"):
            words = tokens(prose(ch))
            for plate,name in PLATES.items():
                if name in words[:5]:
                    found[plate].append((book.attrib["n"]+"."+ch.attrib["n"]," ".join(words[:5]),len(words)))
    return {k: found[k] for k in PLATES}


# Plate identities follow the Vienna folio concordance. White bryony is the
# express synonym in 4.182 and dill begins in the genitive in 3.58.
TRIAL = {"2.104","2.140","2.170","3.148","3.23","3.58","4.182","2.94","2.117","3.31","2.98"}
ORGAN_PREFIXES = ("phull","riz","anth","kaul","karp")


def explicit_organs():
    root = ET.parse(BASE/"dioscorides_wellmann.xml")
    rows = {}
    for book in root.iterfind(".//"+NS+"div[@subtype='book']"):
        for chapter in book.iterfind(".//"+NS+"div[@subtype='chapter']"):
            key = book.get("n")+"."+chapter.get("n")
            if key not in TRIAL:
                continue
            words = tokens(prose(chapter))
            def present(portion):
                return [p for p in ORGAN_PREFIXES if any(w.startswith(p) for w in portion)]
            if key in rows:
                raise ValueError("Duplicate locator")
            rows[key] = dict(length=len(words),first44=present(words[:44]),full=present(words))
    if set(rows)!=TRIAL:
        raise ValueError("Unexpected corpus version")
    return rows


if __name__ == "__main__":
    print(json.dumps(dict(matches=matches(),explicit_mentions=explicit_organs()),indent=2))

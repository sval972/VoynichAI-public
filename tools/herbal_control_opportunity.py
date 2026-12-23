"""Count potential historical controls without loading a rating or a Voynich passage."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
import re
import xml.etree.ElementTree as ET

from tools.plant_card_metadata import BASE

NS = "{http://www.tei-c.org/ns/1.0}"
# Cross-era candidates, not identifications of the Vienna images.
# An identifying title or figure string disambiguates repeated printed chapter numbers.
CANDIDATES = {
    "d_bromos": ("1", "54", "Common Otes", 0),
    "d_euzomon": ("2", "10", "Garden Rocket", 0),
    "d_bliton": ("2", "43", "great white Blite", 0),
    "d_andrakhne": ("2", "148", "Wilde Purslane", 1),
    "d_glekhon": ("2", "221", "Pennie Royall", 0),
    "d_cannabis": ("2", "238", "Steele Hempe", 0),
    "d_bryonia": ("2", "320", "White Bryonie", 0),
    "d_eleoselinon": ("2", "367", "Paludapium", 0),
    "d_anethon": ("2", "412", "Dill", 0),
    "d_apsinthion": ("2", "448", "Broad leased Wormwood", 0),
    "d_erebinthos": ("2", "511", "Cicer sativum", 0),
    "d_glycyrrhiza": ("3", "12", "Glycyrrhiza Echinata Dioscoridis", 0),
    "d_arkeuthis": ("3", "48", "Iuniper tree", 0),
}


def file_checked(name, digest):
    data = (BASE / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError("Historical source version mismatch")
    return data


def flattened(node):
    return " ".join("".join(node.itertext()).split()) if node is not None else ""


def paragraph(node):
    if node.tag in {NS + name for name in ("figure", "head", "gap", "note")}:
        return ""
    return (node.text or "") + "".join(paragraph(child) + (child.tail or "") for child in node)


def gerard():
    tree = ET.fromstring(file_checked("gerard_A01622.xml",
                       "cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    result = {}
    for book in tree.iterfind(".//" + NS + "div[@type='book']"):
        for chapter in book.iterfind(NS + "div[@type='chapter']"):
            figures = " ".join(flattened(f) for f in chapter.iterfind(".//" + NS + "figure/" + NS + "head"))
            for plate, (b, ch, marker, rank) in CANDIDATES.items():
                if (book.get("n"), chapter.get("n")) != (b, ch) or marker not in figures:
                    continue
                if plate in result:
                    raise ValueError("Ambiguous chapter selection")
                sections = [(flattened(d.find(NS+"head")).lower(), d.findall(NS+"p"))
                            for d in chapter.findall(NS+"div") if d.get("type") == "characteristic"]
                description, = [ps for title, ps in sections if "description" in title]
                description = [p for p in description if paragraph(p).strip()]
                remedy = [p for title, ps in sections if "vertue" in title for p in ps]
                words = lambda x: re.findall(r"[a-z]+", x.lower())
                descriptive = words(paragraph(description[rank]))
                therapeutic = words(" ".join(paragraph(p) for p in remedy))
                result[plate] = dict(book=b, chapter=ch, descriptor_paragraph=rank+1,
                                     description=len(descriptive), remedy=len(therapeutic),
                                     usable44=min(len(descriptive),len(therapeutic)) >= 44)
    if set(result) != set(CANDIDATES):
        raise ValueError("Missing declared candidate")
    return result


def manfredi():
    with (BASE / "plant_cards_sources.csv").open(encoding="utf-8-sig") as f:
        slots = defaultdict(list)
        for row in csv.DictReader(f):
            if row["corpus"] == "manfredi":
                scan = int(re.fullmatch(r"f(\d+)[ab]?", row["key"])[1])
                slots[scan].append(row["card"])
    groups = defaultdict(list)
    anchors = {}
    tree = ET.fromstring(file_checked("manfredi_EAD.xml",
                         "a1ce548315c45bbf155e3d68cc7a9793412654aae97f32d40eaf6065e6b2a341"))
    for c in tree.iterfind(".//c[@otherlevel]"):
        folio = c.findtext("did/unitid")
        for link in c.findall("dao"):
            match = re.fullmatch(r"ark:/12148/btv1b6000517p/f(\d+)",link.get("href",""))
            if match:
                anchors[int(match[1])] = folio
        subjects = c.findall("did/unittitle/subject")
        if subjects and subjects[0].text == "Flore":
            groups[folio].append((c.get("id"), [s.text for s in subjects[1:]]))
    if anchors != {118:"f. 55v",361:"f. 177r"} or len(slots) != 17:
        raise ValueError("Scan anchors or source-card roster changed")
    pages = {}
    for scan, cards in sorted(slots.items()):
        # This interpolation is deliberately marked conditional.
        folio = f"f. {(scan-7)//2}{'r' if scan%2 else 'v'}"
        plants = groups[folio]
        pages[scan] = dict(folio=folio, cards=cards, plants=plants,
                           complete=len(cards)==len(plants))
    return pages


if __name__ == "__main__":
    print(json.dumps(dict(gerard=gerard(), conditional_manfredi=manfredi()), indent=2))

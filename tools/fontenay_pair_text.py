"""Diplomatic glyph groups and editorial expansions at the same eligible word IDs."""
from collections import Counter
from hashlib import sha256
import unicodedata as ud
from tools.fontenay_opportunities import admission, clean_xml, SRC, ID


def render(el, arm):
    if el.tag == "choice":
        item = el.find(arm)
        if item is None:
            raise ValueError("missing choice")
        return render(item, arm)
    values = [el.text or ""]
    for child in el:
        values.extend([render(child, arm), child.tail or ""])
    return "".join(x.strip() if "\n" in x else x for x in values)


def signs(text):
    groups = []
    for c in ud.normalize("NFD", text.lower()):
        if ud.category(c).startswith("M") and groups:
            groups[-1] += c
        elif ud.category(c)[0] in "LN" or c in "ꝰ⁊":
            groups.append(c)
        else:
            return ()
    return tuple(groups)


def charters():
    path = SRC / "Fontenay-w.xml"
    assert sha256(path.read_bytes()).hexdigest()=="f0a882f78b149c6f099d67061acc87dee77f29790d2ee9393bd0755ec467038e"
    documents = {}
    for t in clean_xml(path).iter("TEI"):
        if t.find(".//body") is None:
            continue
        page = t.find(".//body//pb").get("facs")
        selected = {r[2] for rows in admission(t, True).values() for r in rows}
        records = []
        for w in t.find(".//body").iter("w"):
            if w.get(ID) not in selected:
                continue
            pair = tuple(signs(render(w, arm)) for arm in ("abbr","expan"))
            if all(pair):
                records.append((w.get(ID), *pair, w.find(".//abbr") is not None))
        documents[page] = (records, len(selected))
    return documents


def codebook(docs):
    symbols = {c for rows,_ in docs.values() for _,a,b,_ in rows for w in (a,b) for c in w}
    return {c:chr(0xe000+i) for i,c in enumerate(sorted(symbols))}

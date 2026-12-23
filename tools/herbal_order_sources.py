"""Read the fixed historical source roles without examining Voynich initials."""
from collections import Counter, defaultdict
import json
import re

from tools.herbal_control_opportunity import NS, file_checked, ET, flattened, paragraph
from tools.f49_tally import ROOT


def mainz():
    path = ROOT/"literature/notes/MAINZ_1484_VISUAL_INITIALS_2026-11-27.json"
    blocks = json.loads(path.read_bytes())["blocks"]
    names = ("latin_heading","german_heading","prose_opening")
    rows = {}
    for block in blocks:
        if block["first"] != len(rows)+1 or len({len(block[k]) for k in names})!=1:
            raise ValueError("Interrupted plate transcription")
        for index, values in enumerate(zip(*(block[k] for k in names), strict=True),block["first"]):
            rows[index] = dict(zip(names,values,strict=True))
    if set(rows)!=set(range(1,151)):
        raise ValueError("Expected all Mainz entries")
    return rows


def mainz_panels():
    rows = mainz()
    # Keep one joint known-label mask for the three comparisons.
    complete = [(n,n+1) for n in range(1,151,2)
                if all("?" not in rows[i].values() for i in (n,n+1))]
    if len(complete)!=72:
        raise ValueError("Historical coverage changed")
    return [complete[i::6][:11] for i in range(6)]


def mainz_control_margins():
    from tools.herbal_initial_order import four_bins
    rows = mainz()
    result = {}
    for role in ("latin_heading", "german_heading", "prose_opening"):
        result[role] = []
        for panel in mainz_panels():
            # Destroy physical pairings before deriving the four source classes.
            pool = sorted(rows[plate][role] for pair in panel for plate in pair)
            arbitrary = list(zip(pool[::2], pool[1::2], strict=True))
            counts = Counter(sign for pair in four_bins(arbitrary) for sign in pair)
            result[role].append(sorted(counts.values(), reverse=True))
    return result


def manfredi():
    source = file_checked("manfredi_EAD.xml","a1ce548315c45bbf155e3d68cc7a9793412654aae97f32d40eaf6065e6b2a341")
    book = ET.fromstring(source).find(".//c[@id='mdgte4687']")
    entries = book.findall("c")
    if len(entries)!=540:
        raise ValueError("Herbal subsection changed")
    sides = defaultdict(list)
    for entry in entries:
        folio = re.fullmatch(r"f\. (\d+)([rv])",entry.findtext("did/unitid",""))
        if not folio:
            continue
        for paragraph in entry.findall("scopecontent/p"):
            text = " ".join(" ".join(paragraph.itertext()).split())
            m = re.match(r"Rubrique : (de) ([a-z])",text,re.I)
            if m:
                sides[int(folio[1]),folio[2]].append((m[1][0].lower(),m[2].lower()))
    return {n:[sides[n,side][0] for side in "rv"] for n in sorted({n for n,_ in sides})
            if all(len(sides[n,side])==1 for side in "rv")}


def gerard_neighboring_descriptions():
    root = ET.fromstring(file_checked("gerard_A01622.xml",
                         "cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    windows = {}
    for book in root.iterfind(".//"+NS+"div[@type='book']"):
        openings = []
        chapters = book.findall(NS+"div[@type='chapter']")
        for chapter in chapters:
            sections = [d for d in chapter.findall(NS+"div[@type='characteristic']")
                        if "description" in flattened(d.find(NS+"head")).casefold()]
            initial = None
            if len(sections)==1:
                for p in sections[0].findall(NS+"p"):
                    match = re.search("[a-zA-Z]",paragraph(p))
                    if match:
                        initial = match[0].casefold()
                        break
            openings.append(initial)
        starts = [j for j in range(len(openings)-21) if all(openings[j:j+22])]
        if not starts or starts[-1]-starts[0]<22:
            raise ValueError("Two nonoverlapping complete chapter windows required")
        for j in (starts[0],starts[-1]):
            v = openings[j:j+22]
            windows[book.get("n"),j+1] = list(zip(v[::2],v[1::2],strict=True))
    return windows

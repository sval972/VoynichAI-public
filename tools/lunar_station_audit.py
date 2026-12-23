"""Independent replay of historical bearing, spelling and wrong-order verdicts."""
import hashlib
import itertools
import json
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def verify():
    directory = ROOT / "literature/raw/LUNAR_MANSIONS"
    checksums = {"agrippa.xml":"be592225c36ffa04bb149dacfe47e21526d5c305cfe93fc3ae8bf22f85ad603f",
                 "biruni.txt":"c3cae9e519b3df16d692378102f895dc73d699892ec8d677e2444694b3eba530",
                 "qutayba.txt":"2ea950440682fe8bdca3b6621e3a34a6a901afa969cceb571ca1cde9d91d465d"}
    for filename, expected in checksums.items():
        if hashlib.sha256((directory/filename).read_bytes()).hexdigest() != expected:
            raise ValueError(filename)
    forms = json.loads((ROOT/"literature/notes/lunar_station_readings_2026-11-26.json").read_bytes())
    chapters = [d for d in ET.parse(directory/"agrippa.xml").iter()
                if any(c.tag.endswith("}head") and "twenty eight Mansions" in "".join(c.itertext()) for c in d)]
    chapter, = chapters
    agrippa = "".join(chapter.itertext())
    start = agrippa.index("The first is called")
    for word in forms["agrippa"]["forms"]:
        start = agrippa.index(word,start) + len(word)
    biruni = (directory/"biruni.txt").read_text("utf8")
    column = biruni[biruni.index("1.  Althurayya"):].split("CHAPTER    XII")[0]
    for word in forms["biruni"]["forms"]:
        found = re.search(r"\s+".join(map(re.escape,word.split())), column)
        if not found:
            raise ValueError(word)
        column = column[found.end():]
    q = [re.split("[«0-9]",l.partition("- ")[2])[0].strip() for l in
         (directory/"qutayba.txt").read_text("utf-8").splitlines() if re.match(r"### \|\| [0-9]+-",l)][:28]
    forms["qutayba"] = {"forms":q, "station_at_first":1}
    saved = json.loads((ROOT/"reports/E2371_lunar_calibration.json").read_bytes())
    for name,data in forms.items():
        printed = data["forms"]
        offset = data["station_at_first"] - 1
        original = [printed[(i-offset)%28] for i in range(28)]
        parts = []
        for label in original:
            label = re.sub(r"[\W_0-9]","", unicodedata.normalize("NFKD",label.casefold()))
            label = label.removeprefix("al").removeprefix("ال")
            parts.append(set(map("".join,zip(label,label[1:]))))
        frequencies = {g:sum(g in row for row in parts) for g in set.union(*parts)}
        edges = {tuple(sorted((a,b))) for a,b in itertools.combinations(range(28),2)
                 if any(frequencies[g] <= 4 for g in parts[a]&parts[b])}
        body = list(range(21))
        foils = {"true":[(i+offset)%28 for i in range(28)]}
        for displacement in range(1,21):
            foils["shift"+str(displacement)] = [(i+displacement)%21 for i in body] + list(range(21,28))
        foils["reverse"] = list(reversed(body))+list(range(21,28))
        for seed in range(200):
            order = sorted((hashlib.sha256(("E2371|%d|%d"%(seed,i)).encode()).hexdigest(),i) for i in body)
            foils["random"+str(seed)] = [i for _,i in order] + list(range(21,28))
        predictions = [(1,4),(1,16),(3,8),(4,7),(4,11),(4,16),(5,6),(6,20),(8,11),(9,12),(11,16),(14,17)]
        for key,order in foils.items():
            ranks = {}
            for direction in (-1,1):
                readings = order if direction==1 else list(reversed(order))
                for pos in range(28):
                    aligned = readings[pos:]+readings[:pos]
                    def matches(a,b):
                        return tuple(sorted((aligned[a-1],aligned[b-1]))) in edges
                    pilot = sum(matches(a,b) for a,b in itertools.combinations(range(22,26),2)) + 2*matches(26,27)
                    held = [p for p in predictions if matches(*p)]
                    start = pos if direction==1 else 27-pos
                    ranks[start,direction] = (pilot,len(held),held)
            best = max((p,h) for p,h,_ in ranks.values())
            bearings = sorted(k for k,(p,h,_) in ranks.items() if (p,h)==best)
            tied = sum(p==best[0] for p,_,_ in ranks.values())
            pairs = ranks[bearings[0]][2]
            disjoint = any(len({v for edge in triple for v in edge})==6 for triple in itertools.combinations(pairs,3))
            qualifies = best[0]>=5 and tied<=2 and len(bearings)==1 and best[1]>=6 and disjoint
            row = saved[name]["panels"][key]
            if (row["anchor"],row["held"],row["anchor_ties"],row["qualifies"],sorted(map(tuple,row["bearings"]))) != (*best,tied,qualifies,bearings):
                raise ValueError((name,key))
        print(name, len(foils), "bearings and verdicts agree")


if __name__=="__main__":
    verify()

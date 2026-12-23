"""Masked Folger coordinate and disagreement intake. Emits only counts, never readings or user IDs."""
import ast
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

ROOT = Path("literature/raw/BAGOT_READER_META")
TARGET = set(range(36,47)) | {473}
CALL = re.compile(r"L\.a\.\s*(\d+)\b", re.I)
CASE = re.compile("[A-Za-z]{3,}")
csv.field_size_limit(16*1024**2)


def decode(value):
    try:
        return json.loads(value)
    except ValueError:
        return ast.literal_eval(value)


def close(a,b):
    return all(abs(x-y) <= t for x,y,t in zip(a,b,(20,10,20,10),strict=True))


def components(spans):
    rest = set(range(len(spans)))
    while rest:
        group = {rest.pop()}
        frontier = set(group)
        while frontier:
            node = frontier.pop()
            adjacent = {j for j in rest if close(spans[node][0],spans[j][0])}
            rest -= adjacent
            group |= adjacent
            frontier |= adjacent
        yield [spans[i] for i in sorted(group)]


def anchored_conflicts(three):
    # Secondary intake tolerates offset spans if the immediate flanks locate one word uniquely.
    indexes = []
    for record in three:
        words = record[4].split()
        index = defaultdict(list)
        for left, word, right in zip(words, words[1:], words[2:]):
            if all(re.fullmatch("[A-Za-z]+", item) for item in (left, word, right)):
                index[left.lower(), right.lower()].append(word.lower())
        indexes.append(index)
    for key in sorted(set.intersection(*(set(index) for index in indexes))):
        if any(len(index[key]) != 1 for index in indexes):
            continue
        words = [index[key][0] for index in indexes]
        if len(set(map(len, words))) != 1:
            continue
        diff = [column for column in zip(*words) if len(set(column)) > 1]
        if len(diff) == 1 and set(diff[0]) not in ({"u","v"},{"i","j"},{"s","f"}):
            yield diff[0]


def intake():
    spans = defaultdict(list)
    people = defaultdict(set)
    physical = defaultdict(set)
    count = Counter()
    faces = {}
    path = ROOT/"ivt.csv"
    with path.open(encoding="utf-8-sig",newline="") as stream:
        for row in csv.DictReader(stream):
            if not CALL.search(row["subject_data"]):
                continue
            md = decode(row["subject_data"])
            match = CALL.fullmatch(md.get("Call Number","") or "")
            if not match:
                continue
            n = int(match[1])
            if n not in TARGET | {35, 47, 48}:
                continue
            key = (n,row["folio/page"])
            subject = row["subject_ids"]
            faces[subject] = key
            physical[key].add(subject)
            if n in TARGET:
                count["classifications"] += 1
            user = row["user_id"]
            if not user or not row["T2"]:
                continue
            for i,obj in enumerate(decode(row["T2"])):
                if obj.get("type")!="text" or not obj.get("complete") or not obj.get("text"):
                    continue
                a,b = obj.get("startPoint"), obj.get("endPoint")
                if not a or not b or a["x"]>=b["x"]:
                    continue
                coord=(a["x"],a["y"],b["x"],b["y"])
                spans[subject].append((coord,user,int(row["classification_id"]),i,obj["text"]))
                people[key].add(user)
    rows = defaultdict(Counter)
    conflicts=[]
    safe_demo=[]
    for subject, records in sorted(spans.items()):
        n,face = faces[subject]
        c=rows[n]
        if len(physical[n,face])!=1 or "-" in face:
            c["spans_on_duplicate_or_spread_subjects"]+=len(records)
            continue
        c["registered_spans"]+=len(records)
        viable=0
        for group in components(records):
            if len({s[1] for s in group})<3:
                continue
            if not all(close(a[0],b[0]) for a,b in combinations(group,2)):
                c["nonclique_components"]+=1
                if n not in TARGET and len(safe_demo)<4:safe_demo.append({"case":"refused chain","points":[s[0] for s in group[:8]]})
                continue
            # One first contribution per registered reader. Never choose a reading for its content.
            participants={}
            for s in sorted(group,key=lambda s:(s[2],s[3])):
                participants.setdefault(s[1],s)
            three=list(participants.values())[:3]
            c["three_reader_spans"]+=1
            viable+=1
            if n not in TARGET and not any(v["case"]=="accepted triple" for v in safe_demo):
                safe_demo.append({"case":"accepted triple","points":[s[0] for s in three]})
            for a,b,d in anchored_conflicts(three):
                c["broader_disputed"] += 1
                c["broader_first_two_disagree"] += a != b
                c["broader_third_can_resolve"] += a != b and d in (a,b)
                c["broader_three_different"] += len({a,b,d}) == 3
            words=[r[4].split() for r in three]
            if len(set(map(len,words))) != 1:
                continue
            for k,ws in enumerate(zip(*words,strict=True)):
                if not all(CASE.fullmatch(w) for w in ws) or len(set(map(len,ws)))!=1:
                    continue
                if k==0 or k+1==len(words[0]):
                    continue
                neighbors=[(w[k-1],w[k+1]) for w in words]
                if len(set(neighbors))!=1 or not all(CASE.fullmatch(t) for t in neighbors[0]):
                    continue
                if any(sum((w[l-1],w[l+1])==neighbors[0] for l in range(1,len(w)-1))!=1 for w in words):
                    continue
                dif=[j for j,cs in enumerate(zip(*ws)) if len(set(cs))>1]
                if len(dif)!=1:
                    continue
                j,=dif
                alternatives=[w[j] for w in ws]
                if not 0<j<len(ws[0])-1 or len({a.lower() for a in alternatives})<2:
                    continue
                if {a.lower() for a in alternatives} in ({"u","v"},{"i","j"},{"s","f"}):
                    continue
                c["disputed_interiors"]+=1
                c["first_two_disagree"]+=alternatives[0]!=alternatives[1]
                c["third_resolves_first_two"]+=(alternatives[0]!=alternatives[1] and alternatives[2] in alternatives[:2])
                c["three_distinct"]+=len(set(alternatives))==3
                if n in TARGET:
                    conflicts.append((n,face,subject,tuple(s[0] for s in three),k,j))
        if viable:c["faces_with_spans"]+=1
    by_request=[(n,f) for n,f in physical if n in TARGET]
    dataset = json.loads((ROOT/"dataset.json").read_bytes())["data"]["latestVersion"]
    file,=[i["dataFile"] for i in dataset["files"] if i["dataFile"]["id"]==10463781]
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream,"md5").hexdigest()==file["checksum"]["value"]
    return {"metadata":dict(count,letters=len(TARGET),face_labels=len(by_request),
                            subjects=sum(len(physical[k]) for k in by_request),
                            face_labels_three_accounts=sum(len(people[k])>=3 for k in by_request)),
            "by_letter":{n:dict(rows[n]) for n in sorted(TARGET)},
            "non_target_check":dict(counts={n:rows[n] for n in (35,47,48)},examples=safe_demo),
            "positions_only":conflicts,
            "eligible_single_face_labels":[[n,f,len(people[n,f])] for n,f in sorted(by_request)
                 if "-" not in f and len(physical[n,f])==1]}
if __name__=="__main__":
    out=intake()
    path=Path("results/exploratory/20261202_bagot_masked.json")
    path.write_text(json.dumps(out,indent=2)+"\n")
    print(out["metadata"],out["by_letter"],len(out["positions_only"]))

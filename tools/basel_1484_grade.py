"""Grade preserved Basel returns against the previously committed plate crosswalk."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import unicodedata

from tools.basel_1484_packets import HAND, OUT, ROLES


def norm(word, delete=False):
    if word is None:
        return None
    s=unicodedata.normalize("NFD",word.casefold()).strip()
    while s and unicodedata.category(s[0]).startswith("P"):
        s=s[1:]
    while s and unicodedata.category(s[-1]).startswith("P"):
        s=s[:-1]
    if not s or "?" in s or any(x.isspace() for x in s):
        return None
    if delete:
        s=s[1:]
        while s and unicodedata.combining(s[0]):
            s=s[1:]
    return unicodedata.normalize("NFC",s.translate(str.maketrans(
        {"v":"u","j":"i","æ":"ae","œ":"oe","ſ":"s"})))


def match(heading, complete, opener, whole, delete):
    count=len(heading) if whole else 1
    if (whole and not complete) or not heading or not 1<=count<=6 or len(opener)<count:
        return None
    left=[norm(w) for w in heading[:count]]
    right=[norm(w,delete and i==0) for i,w in enumerate(opener[:count])]
    return None if None in left+right else left==right


def category(true, wrong):
    if true is None or wrong is None:
        return "unreadable"
    return {(True,False):"correct_unique",(False,True):"wrong_unique",
            (True,True):"ambiguous",(False,False):"absent"}[true,wrong]


def read(role):
    directory=HAND/ROLES[role]/"received"
    raw=(directory/"READING.json").read_bytes()
    assert sha256(raw).hexdigest()==json.loads((directory/"archive.json").read_bytes())["result_sha256"]
    originals=json.loads(raw.decode("utf-8-sig"))
    rows={r["id"]:r for r in originals["rows"]}
    assert len(rows)==len(originals["rows"])
    return rows


def grade():
    key=json.loads((OUT/"reader_map.json").read_bytes())
    fields,openers=read("fields"),read("incipits")
    assert set(fields)==set(key["ids"]["fields"].values())
    assert set(openers)==set(key["ids"]["incipits"].values())
    rows=[]
    names=("latin_first","latin_full","german_first","german_full","latin_first_delete")
    for n, wrong in key["roster"].items():
        own,foil=[fields[key["ids"]["fields"][str(k)]] for k in (n,wrong)]
        op=openers[key["ids"]["incipits"][n]]["words"]
        row=dict(plate=int(n),decoy=wrong)
        firsts=[norm(f["latin"][0]) if f["latin"] else None for f in (own,foil)]
        row["same_latin_initial"]=bool(all(firsts) and firsts[0][0]==firsts[1][0]) if all(firsts) else None
        for lang in ("latin","german"):
            row[lang+"_heading_words"]=len(own[lang]) if own[lang+"_complete"] else None
        for name in names:
            lang,spec,*rest=name.split("_")
            a,b=(match(f[lang],f[lang+"_complete"],op,spec=="full",bool(rest)) for f in (own,foil))
            row[name]=dict(own=a,neighbor=b,outcome=category(a,b))
        rows.append(row)
    summary={}
    for nm in names:
        offers=[row[nm] for row in rows]
        counts=Counter(v["outcome"] for v in offers)
        summary[nm]=dict(total=len(offers),readable=len(offers)-counts["unreadable"],
            categories=dict(counts),own_matches=sum(v["own"] is True for v in offers),
            own_readable=sum(v["own"] is not None for v in offers),
            wrong_matches=sum(v["neighbor"] is True for v in offers),
            wrong_readable=sum(v["neighbor"] is not None for v in offers))
    primary=summary["latin_first"]
    counts=primary["categories"]
    passed=(primary["readable"]>=32 and counts.get("correct_unique",0)>=19 and
            counts.get("correct_unique",0)>counts.get("wrong_unique",0))
    return dict(plate_rows=rows,summary=summary,discriminates=passed)


if __name__=="__main__":
    result=grade()
    raw=(json.dumps(result,indent=2)+"\n").encode()
    file=OUT/"grades.json"
    if file.exists():assert file.read_bytes()==raw
    else:file.write_bytes(raw)
    print(json.dumps(result["summary"],indent=2),result["discriminates"])

"""Rebuild all offers from plate numbers and compare all five outcomes to the saved grade."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import unicodedata

from tools.basel_1484_packets import OUT, HAND, ROLES


def letters(s, drop):
    if s is None:
        return None
    text=list(unicodedata.normalize("NFD",s.strip().casefold()))
    for reverse in (False,True):
        if reverse:text.reverse()
        while text and unicodedata.category(text[0])[0]=="P":text.pop(0)
        if reverse:text.reverse()
    if not text or "?" in text or any(c.isspace() for c in text):
        return None
    if drop:
        text.pop(0)
        while text and unicodedata.combining(text[0]):text.pop(0)
    table={"j":"i","v":"u","œ":"oe","æ":"ae","ſ":"s"}
    return unicodedata.normalize("NFC","".join(table.get(ch,ch) for ch in text))


def verify():
    archive=json.loads((OUT/"reader_map.json").read_bytes())
    view={}
    for role,rid in ROLES.items():
        ids=archive["ids"][role]
        orig=(HAND/rid/"received/READING.json").read_bytes()
        env=json.loads((HAND/rid/"received/return.json").read_bytes())
        assert sha256(orig).hexdigest()==env["result_sha256"]
        rows=json.loads(orig)["rows"]
        inv={v:int(k) for k,v in ids.items()}
        assert len(rows)==len(inv) and {r["id"] for r in rows}==set(inv)
        view[role]={inv[r["id"]]:r for r in rows}
    old=json.loads(Path("literature/notes/MAINZ_1484_VISUAL_INITIALS_2026-11-27.json").read_bytes())
    alphabet="".join(block["latin_heading"] for block in old["blocks"])
    results=json.loads((OUT/"grades.json").read_bytes())
    assert [r["plate"] for r in results["plate_rows"]]==list(range(2,151,4))
    for r in results["plate_rows"]:
        plate=r["plate"]
        other=min((p for p in range(1,151) if p!=plate and alphabet[p-1]==alphabet[plate-1]),
                  key=lambda p:(abs(plate-p),p))
        assert other==r["decoy"]
        op=view["incipits"][plate]["words"]
        for role in ("latin","german"):
            for mode in (("first","full","first_delete") if role=="latin" else ("first","full")):
                offered=[]
                for p in (plate,other):
                    row=view["fields"][p]
                    label=row[role] if mode=="full" else row[role][:1]
                    full_enough=mode!="full" or row[role+"_complete"]
                    val=None
                    if full_enough and 0<len(label)<=len(op):
                        lhs=[letters(v,False) for v in label]
                        rhs=[letters(v,mode=="first_delete" and i==0) for i,v in enumerate(op[:len(label)])]
                        if None not in lhs+rhs:val=lhs==rhs
                    offered.append(val)
                a,b=offered
                expected=("unreadable" if None in offered else "ambiguous" if all(offered)
                          else "correct_unique" if a else "wrong_unique" if b else "absent")
                assert r[role+"_"+mode]==dict(own=a,neighbor=b,outcome=expected)
    rr=results["plate_rows"]
    return {"plate_offers":len(rr),"endpoint_rows_verified":len(rr)*5,
            "distinct_heading_plates":len(view["fields"]),
            "printed_latin_heading_lengths":dict(Counter(str(r["latin_heading_words"]) for r in rr)),
            "printed_german_heading_lengths":dict(Counter(str(r["german_heading_words"]) for r in rr)),
            "same_initial_confirmed":sum(r["same_latin_initial"] is True for r in rr),
            "earlier_plate_33_heading_geometry_adjusted":True,
            "grade_sha256":sha256((OUT/"grades.json").read_bytes()).hexdigest()}


if __name__=="__main__":
    record=verify()
    (OUT/"audit.json").write_text(json.dumps(record,indent=2)+"\n")
    print(record)

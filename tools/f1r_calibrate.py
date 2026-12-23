"""Grade only known Latin, Italian and synthetic wrong-key controls for E2366."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json

from tools.f1r_column_admission import COLUMNS, ROOT, SIGNS, encode, pliny_forms, reference_forms, support, triple, vulgate_forms
from tools.f1r_column_frames import latin_forms

OUT = ROOT/"results/E2366"


def keybook():
    result={}
    for side,letters in COLUMNS.items():
        result[side] = letters
        result[side+"_near"] = "".join(letters[i] for i in (1,0,3,2,5,4,7,6,8,9,10,11))
        result[side+"_rotated"] = letters[1:]+letters[:1]
    return result


def histogram(forms, letters):
    cells=defaultdict(Counter)
    for form in forms:
        got=triple(encode(form,letters))
        if got:
            a,b,c=got
            cells[a+c][b]+=1
    return dict(cells)


def top(counts, global_counts):
    return min(SIGNS,key=lambda b:(-counts.get(b,0),-global_counts[b],SIGNS.index(b)))


def fixed_guesses(frames):
    keys=keybook()
    by_frame={f:{} for f in frames}
    for name,letters in keys.items():
        cells=histogram(reference_forms(),letters)
        total=Counter()
        for row in cells.values():
            total.update(row)
        for f in frames:
            by_frame[f][name]=top(cells.get(f,{}),total)
            if name in COLUMNS:
                by_frame[f][name+"_unigram"]=top(total,total)
    return by_frame


def fraction_mean(items):
    return sum(items,Fraction(0))/len(items)


def scores(rows, cells):
    return {model:fraction_mean([Fraction(rows[f]["hits"][model],rows[f]["n"]) for f in cells])
            for model in rows[cells[0]]["hits"]}


def decision(rows, positive):
    cells=[f for f,r in rows.items() if r["n"]>=3]
    if len(cells)<(7 if positive else 5):
        return dict(verdict="unassessable",eligible=cells)
    overall=scores(rows,cells)
    omitted={f:scores(rows,[g for g in cells if g!=f]) for f in cells}
    details={}
    for side,other in [("left","right"),("right","left")]:
        rivals=[side+"_near",side+"_rotated",side+"_unigram"]
        lead=overall[side]-overall[other]
        excess=overall[side]-max(overall[r] for r in rivals)
        wins=sum(rows[f]["hits"][side]>rows[f]["hits"][other] for f in cells)
        leave=min(s[side]-max(s[r] for r in [other,*rivals]) for s in omitted.values())
        yes=(overall[side]>=Fraction(35,100) and lead>=Fraction(1,10) and excess>=Fraction(1,20)
             and wins*5>=4*len(cells) and leave>0)
        details[side]=dict(accuracy=str(overall[side]),over_other=str(lead),over_comparator=str(excess),
                           strict_cell_wins=wins,min_omission_lead=str(leave),qualifies=yes)
    winners=[side for side,d in details.items() if d["qualifies"]]
    return dict(verdict=winners[0] if winners else "neither",eligible=cells,details=details,
                scores={k:str(v) for k,v in overall.items()},
                omissions={f:{k:str(v) for k,v in s.items()} for f,s in omitted.items()})


def grade_known(name,forms,model,guesses):
    hist=histogram(forms,keybook()[model])
    rows={}
    for f,forecasts in guesses.items():
        observed=hist.get(f,Counter())
        rows[f]=dict(n=sum(observed.values()),middle=dict(sorted(observed.items())),
                     hits={k:observed.get(b,0) for k,b in forecasts.items()})
    positive=name!="Dante" and model in COLUMNS
    expected=model if positive else "neither"
    scored=decision(rows,positive)
    return dict(source=name,encoding=model,expected=expected,rows=rows,scored=scored,
                passed=scored["verdict"]==expected)


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    native,known=support()  # Masked counts only. No native outcome table is produced.
    frames=sorted(k for k,n in native.items() if n>=3 and all(p[k]>=3 for p in known.values()))
    if len(frames)!=7 or sum(native[k] for k in frames)!=83:
        raise ValueError("Changed frozen geometry")
    guesses=fixed_guesses(["".join(k) for k in frames])
    if any(r["left"]==r["right"] for r in guesses.values()):
        raise ValueError("Disagreement fixture changed")
    cases=[]
    for name,forms in [("Pliny",pliny_forms()),("Vulgate",vulgate_forms()),("Dante",latin_forms("divina_commedia.txt"))]:
        for model in (COLUMNS if name=="Dante" else keybook()):
            cases.append(grade_known(name,forms,model,guesses))
    record=dict(guesses=guesses,native_opportunity={"".join(k):native[k] for k in frames},
                panels=cases,passed=all(c["passed"] for c in cases))
    data=(json.dumps(record,indent=2,sort_keys=True)+"\n").encode()
    dest=OUT/"calibration.json"
    if dest.exists() and dest.read_bytes()!=data:
        raise ValueError("Existing result differs")
    if not dest.exists():
        dest.write_bytes(data)
    print(sha256(data).hexdigest(), "calibration",record["passed"])
    for c in cases:
        s=c["scored"]
        print(c["source"],c["encoding"],s["verdict"],len(s["eligible"]),
              [(k,round(float(Fraction(d["accuracy"])),3),d["strict_cell_wins"]) for k,d in s.get("details",{}).items()])


if __name__=="__main__":
    run()

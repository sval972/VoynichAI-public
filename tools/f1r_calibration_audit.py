"""Reconstruct every E2366 known-control forecast, case count and verdict without manuscript data."""
from collections import Counter, defaultdict
from fractions import Fraction
import json

from tools.f1r_column_admission import ROOT, pliny_forms, reference_forms, vulgate_forms
from tools.f1r_column_frames import latin_forms

SYMBOLS="darofspbtInc"


def read_window(word):
    run=[]
    i=0
    while i<len(word):
        s=word[i]
        if word[i:i+3] in ("ckh","cth","cfh","cph"):
            step,unit=3,None
        elif word[i:i+2] in ("ch","sh"):
            step,unit=2,None
        elif s in "ai":
            j=i+1
            while j<len(word) and word[j]=="i":
                j+=1
            if j<len(word) and word[j]=="n":
                step=j-i+1
                unit="I" if word[i:j+1]=="in" else None
            else:
                step,unit=1,("a" if s=="a" else None)
        else:
            step,unit=1,s if s in SYMBOLS else None
        i+=step
        if unit is None:
            run=[]
        else:
            run.append(unit)
            if len(run)==3:
                return run[0]+run[2],run[1]
    return None


def recon(forms,letters):
    lookup=dict(zip(letters,("d","a","r","o","f","s","p","b","t","in","n","c")))
    counted=defaultdict(Counter)
    for word in forms:
        probe=read_window("".join(lookup.get(x,"z") for x in word))
        if probe:
            frame,answer=probe
            counted[frame][answer]+=1
    return counted


def audit():
    record=json.loads((ROOT/"results/E2366/calibration.json").read_bytes())
    letters={"left":"abceopstxfgh","right":"bcdfpqtuyghi"}
    for k,s in list(letters.items()):
        letters[k+"_near"]="".join(s[i^1] if i<8 else s[i] for i in range(len(s)))
        letters[k+"_rotated"]=s[1:]+s[0]
    predictions={k:{} for k in record["guesses"]}
    for model,ls in letters.items():
        h=recon(reference_forms(),ls)
        base=sum(h.values(),Counter())
        for k in predictions:
            predictions[k][model]=max(SYMBOLS,key=lambda g:(h[k][g],base[g]))
            if model in ("left","right"):
                predictions[k][model+"_unigram"]=max(SYMBOLS,key=lambda g:base[g])
    assert predictions==record["guesses"]
    known={"Pliny":pliny_forms(),"Vulgate":vulgate_forms(),"Dante":latin_forms("divina_commedia.txt")}
    passed=True
    for panel in record["panels"]:
        source,model=panel["source"],panel["encoding"]
        h=recon(known[source],letters[model])
        available=[]
        for k,pred in predictions.items():
            row=panel["rows"][k]
            assert dict(h[k])==row["middle"] and h[k].total()==row["n"]
            assert {m:h[k][q] for m,q in pred.items()}==row["hits"]
            if row["n"]>=3:
                available.append(k)
        positive=source!="Dante" and model in ("left","right")
        scored=panel["scored"]
        assert set(scored["eligible"])==set(available)
        verdict="unassessable"
        if len(available)>=(7 if positive else 5):
            verdict="neither"
            def get_scores(cells):
                return {m:sum(Fraction(h[k][predictions[k][m]],h[k].total()) for k in cells)/len(cells)
                        for m in predictions[cells[0]]}
            full=get_scores(available)
            assert {m:str(v) for m,v in full.items()}==scored["scores"]
            for side,other in [("left","right"),("right","left")]:
                pool=[side+"_rotated",side+"_near",side+"_unigram"]
                wins=sum(h[k][predictions[k][side]]>h[k][predictions[k][other]] for k in available)
                lower=Fraction(1)
                for k in available:
                    omit=get_scores([a for a in available if a!=k])
                    assert {m:str(v) for m,v in omit.items()}==scored["omissions"][k]
                    lower=min(lower,min(omit[side]-omit[r] for r in pool+[other]))
                lead=full[side]-full[other]
                excess=min(full[side]-full[r] for r in pool)
                yes=full[side]>=Fraction(7,20) and lead>=Fraction(1,10) and excess>=Fraction(1,20) and wins>=(4*len(available)+4)//5 and lower>0
                assert scored["details"][side]==dict(accuracy=str(full[side]),over_other=str(lead),
                    over_comparator=str(excess),strict_cell_wins=wins,min_omission_lead=str(lower),qualifies=yes)
                if yes:
                    verdict=side
        expected=model if positive else "neither"
        assert verdict==scored["verdict"] and panel["expected"]==expected and panel["passed"]==(expected==verdict)
        passed=passed and expected==verdict
    assert passed==record["passed"]
    return dict(panels=len(record["panels"]),passed=passed,forecasts_rebuilt=True,all_omissions_match=True)


if __name__=="__main__":
    print(audit())

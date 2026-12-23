"""External and invented checks for the conditional spacing opportunity census."""
from fractions import Fraction
from itertools import product
from collections import Counter
from pathlib import Path
import json
import re


def held_reader(bits):
    # One matched pair at the same center per sheet, with complementary exterior
    # cues. Learn cue direction exclusively on other sheets. Ties earn 1/2.
    def credit(i):
        train=sum(bits)-bits[i]
        if train==len(bits)-1-train:return Fraction(1,2)
        return int(bits[i]==int(train>(len(bits)-1)/2))
    return sum(credit(i) for i in range(len(bits)))


def main():
    cases=list(product((0,1),repeat=8))
    ranks=Counter(held_reader(x) for x in cases)
    rates={}
    for name,prob in (("null",Fraction(1,2)),("genuine_dependence",Fraction(3,4)),
                      ("latent_lexical_mixture",Fraction(3,4))):
        detect=Fraction()
        for x in cases:
            score=held_reader(x)
            p=Fraction(sum(n for s,n in ranks.items() if s>=score),len(cases))
            if p<=Fraction(1,20) and score>4:
                detect+=prob**sum(x)*(1-prob)**(8-sum(x))
        rates[name]=float(detect)
    assert rates["genuine_dependence"]==rates["latent_lexical_mixture"]
    assert rates["null"]<=.05
    lines=Path("literature/raw/KETHAM_EDITION/TEXT.CHS.txt").read_text(encoding="utf8").splitlines()
    assert "enla" in lines[5356].split() and "en la drecha" in lines[5357]
    assert "por spacio de dos dedos" in lines[549]
    edition={}
    for name,rx in (("en la",r"\ben la\b"),("enla",r"\benla\b"),("de dos",r"\bde dos\b"),("dedos",r"\bdedos\b")):
        edition[name]=sum(len(re.findall(rx,l.lower())) for l in lines if not any(s in l for s in "{}[]"))
    return dict(model_sheets=8,distinct_permutations=len(cases),rates=rates,
                actual_zero_pairs=dict(null="no contrast",genuine="no contrast",mixture="no contrast"),
                literal_line_counts=edition)

if __name__=="__main__":
    result=main()
    print(result)
    Path("results/preparation/soft_space_controls.json").write_text(json.dumps(result,indent=2)+"\n")

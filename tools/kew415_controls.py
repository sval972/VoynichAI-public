"""Development comparisons on published and invented material. No manuscript input."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import json
import random

from tools.kew415_role_solver import accepts, minimum

A,B = "optimus","dominus"
TABLE = ("abcdefg","hiklmno","pqrstuw","xy=abcd","efghikl","mnopqrs","tuwxyza")
NULLS = "abcefghs"
forms = {}
for y,row in enumerate(TABLE):
    assert len(row)==7
    for x,plain in enumerate(row):
        forms.setdefault(plain,[]).append(A[x]+B[y])


def opaque(words):
    symbols = sorted(set("".join(words)))
    handles = list(range(173,173+len(symbols)))
    random.Random(1628).shuffle(handles)
    return [tuple(dict(zip(symbols,handles))[s] for s in word) for word in words]


def compare(words, orders):
    codes = opaque(words)
    out = {}
    for name,trial in [("original",codes)]+[(str(i),[tuple(random.Random(i*1009+j).sample(w,len(w))) for j,w in enumerate(codes)]) for i in orders]:
        for unordered,phase,tag in [(True,True,"multiset"),(False,True,"ordered"),(False,False,"forward")]:
            if unordered and name!="original":
                continue # same multiset by construction
            out.setdefault(name,{})[tag]=minimum(trial,unordered=unordered,free_phase=phase)
    return out


def feasibility_two(first,second):
    # All distinct (role-A set, role-B set) signatures; multiplicity is physical order count.
    def signatures(word):
        return Counter((frozenset(w[::2]),frozenset(w[1::2])) for w in set(permutations(word)))
    x,y = signatures(first),signatures(second)
    examined=admitted=0
    for (a,b),cnt in x.items():
        for (c,d),freq in y.items():
            a1,b1=a|c,b|d
            both=len(a1 & b1)
            # Put required shared signs in the common stock, and overflow beyond two
            # first-only and two second-only slots in remaining shared slots.
            need=both+max(0,len(a1-b1)-2)+max(0,len(b1-a1)-2)
            examined+=cnt*freq
            admitted+=int(need<=5)*cnt*freq
    return dict(examined=examined,admitted_with_forward_only_and_zero_nulls=admitted)


def main():
    first,second="oduoid","ilpusi"
    normalized="iipusi"
    true={s:"".join(r for r,g in zip("ABN",(A,B,NULLS)) if s in g) for s in set(A+B+NULLS)}
    assert all(chunk in forms[c] for w in (first,normalized) for c,chunk in zip("and",[w[i:i+2] for i in range(0,6,2)]))
    assert not accepts(second,true,False,False)
    # A recoverable inner word from the long printed demonstration, with supplied
    # plaintext and boundary. Never count it as an independent physical inscription.
    sub="os"+"uu"+"mn"+"on"+"mm"+"in"+"s"
    assert all(sub[2*i:2*i+2] in forms[c] for i,c in enumerate("trieth"))
    assert sub[-1] in NULLS
    literal_long="mmpomomdo"+"osuumnonmmins"+"od10a"+"mminmnfgsdsve"
    rng=random.Random(415)
    plain="".join(sorted(c for c in forms if c!="="))
    generated=["".join(rng.choice(forms[rng.choice(plain)]) for _ in range(3))+
               (rng.choice(NULLS) if j%3==2 else "") for j in range(18)]
    cases={"worked_verbatim":[first,second],"worked_table":[first,normalized],
           "generous_inner_word":[first,normalized,sub],"printed_mixed":[first,second,literal_long],
           "invented":generated}
    results={}
    for name,words in cases.items():
        results[name]=compare(words,range(1,2) if name in ("invented","printed_mixed") else range(1,33))
        print(name,{k:Counter(t[k]["minimum"] for t in results[name].values() if k in t) for k in ("ordered","forward","multiset")},flush=True)
    results["all_short_orders"]={s:feasibility_two(first,s) for s in (second,normalized)}
    results["supplied_key"]={"first":accepts(first,true,False,False),"second_verbatim":accepts(second,true,False,False),
        "second_table":accepts(normalized,true,False,False),"inner_word":accepts(sub,true,False,False),
        "long_verbatim":accepts(literal_long,true,False,False),"forms_for_a_n_d":{k:forms[k] for k in "and"}}
    results["source_words"]={name:words for name,words in cases.items()}
    # An explicitly constructed mixed dispatch. 314 is an illustrative digit group;
    # no historical name or value for it is asserted. The ordinary word is in clear.
    mixed = [first,"and","314"]
    results["labelled_mixed"] = dict(inputs=mixed,channels=["coordinate","clear","number"],
        given_key_accepted=[accepts(w,true,False,False) for w in mixed],
        free_key=minimum(opaque(mixed)),count_only=minimum(opaque(mixed),unordered=True))
    # A transparent table replay of the intended long phrase, distinct from its
    # editorially troublesome printed carrier.
    results["table_demonstration"] = {
        word: " ".join(forms[ch][0] for ch in word) for word in ("time","trieth","at","things")}
    Path("results/feasibility/kew415/controls.json").write_text(json.dumps(results,indent=2)+"\n")
    print(results["all_short_orders"],results["supplied_key"])


if __name__=="__main__":
    main()

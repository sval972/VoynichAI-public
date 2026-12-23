"""Timing only, known fixed tables and invented signs. No optimizer or historical corpus."""
from collections import defaultdict
from math import fsum,log2
from random import Random
from time import process_time
import json


def main():
    rng=Random(71283)
    alphabet=27  # an invented source alphabet including an explicit word separator
    emitted=13
    trans=[]
    for _ in range(alphabet):
        counts=[rng.randint(1,20) for _ in range(alphabet)]
        trans.append([v/sum(counts) for v in counts])
    choices=[((c%emitted,), (c%emitted,(c+1)%emitted),
              ((c+2)%emitted,(c+3)%emitted,(c+4)%emitted,(c+5)%emitted)) for c in range(alphabet)]
    observed=[rng.randrange(emitted) for _ in range(4096)]
    states={(0,()):1.}
    stop=1/128
    start=process_time()
    loss=0
    for x in observed:
        nxt=defaultdict(float)
        total=0.
        for (prev,tail),v in states.items():
            if tail:
                total+=v
                if tail[0]==x:
                    nxt[prev,tail[1:]]+=v
            else:
                total+=v*stop
                for c,prob in enumerate(trans[prev]):
                    weight=v*(1-stop)*prob/3
                    for code in choices[c]:
                        total+=weight
                        if code[0]==x:
                            nxt[c,code[1:]]+=weight
        assert abs(total-1)<1e-12
        z=fsum(nxt.values())
        loss-=log2(z)
        states={k:v/z for k,v in nxt.items()}
    print(json.dumps(dict(letters=alphabet,surface=emitted,length=len(observed),aliases=3,
                          max_width=4,seconds=process_time()-start,mean_bits=loss/len(observed))))


if __name__=="__main__":
    main()

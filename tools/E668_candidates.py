"""Fixed source-free generator, seed and count prospectively registered."""
import random
def candidates():
    rng=random.Random(668)
    fragments=['a','b','ch','dy','[a:b]','{ch}','?','@123;','A','','e\u0301','אב','[a.b]','{a,b}']
    inserts=['<%>','<$>','<@H=A>','<!note>','<->','<~>',' ','\t','\n','\u00a0','\u2003']
    for i in range(4096):
        raw=rng.choice(fragments)
        for _ in range(rng.randrange(6)):raw+=rng.choice(['.',','])+rng.choice(fragments)
        for _ in range(rng.randrange(5)):
            j=rng.randrange(len(raw)+1);raw=raw[:j]+rng.choice(inserts)+raw[j:]
        yield dict(case_id=i,raw=raw)

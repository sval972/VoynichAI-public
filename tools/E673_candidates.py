import random
def candidates():
    rng=random.Random(673);pieces=['',' \t','## note',' \t## PAGE 1','## PAGE 2','## PAGE 02','## PAGE 1','## PAGE x','##PAGE 5','# grr zs','#grr?','#','L i t :','{ x. ? }','*tri..* geselleN','א β','\u00a0','## PAGE ١','## PAGE 7 \t','" uh grr']
    for i in range(4096):
        text=''.join(rng.choice(pieces)+rng.choice(['\n','\r\n']) for _ in range(rng.randrange(16)))
        if rng.choice([False,True]):text+=rng.choice(pieces)
        yield dict(case_id=i,source_role=rng.choice(['CIPHER_INPUT_DEVELOPMENT','TRUTH_ONLY_DEVELOPMENT']),raw_utf8_text=text)

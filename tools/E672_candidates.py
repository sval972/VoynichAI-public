import random
def candidates():
    rng=random.Random(672);lines=['abc','','### | abc','### || اسم','### $ ערער','### |$ mixed','###bad','### \t|\t title  ','### |','###  text','א العربية','x\ry']
    for i in range(2048):
        text=''.join(rng.choice(lines)+rng.choice(['\n','\r\n']) for _ in range(rng.randrange(20)))
        if rng.choice([False,True]):text+=rng.choice(lines)
        data=text.encode('utf8');yield dict(case_id=i,raw_utf8_text=text,body_start_byte=rng.randrange(len(data)+1))

import random
def candidates():
    rng=random.Random(674)
    for i in range(1024):
        events=[('PAGE',str(rng.randrange(1,20)))]+[rng.choice([('BODY',''),('BODY',''),('CATCH',''),('COMMENT','## note'),('PAGE',str(rng.randrange(1,20)))]) for _ in range(rng.randrange(10))]
        other=list(events);mode=i%8
        if mode==1:other.append(('BODY',''))
        if mode==2 and len(other)>1:other.pop(rng.randrange(len(other)))
        if mode==3:other[0]=('PAGE',str(100+i))
        if mode==4:other.append(('COMMENT','## different'))
        if mode==5:other.insert(0,('BODY',''))
        if mode==6:events=[('PAGE','2'),('BODY',''),('PAGE','1'),('BODY','')];other=list(events)
        def render(seq,answer):
            lines=[]
            for kind,value in seq:
                if rng.randrange(3)==0:lines.append(rng.choice(['',' \t']))
                if kind=='PAGE':text='##'+rng.choice(['',' ','\t'])+'PAGE '+value
                elif kind=='COMMENT':text=value
                elif kind=='CATCH':text='#'+(' clue' if answer else ' grr? zs')
                else:text='some *tri* geselleN' if answer else 'L grr lam :'
                lines.append(rng.choice(['',' ','\t'])+text+rng.choice(['',' ','\t']))
            return rng.choice(['\n','\r\n']).join(lines)+rng.choice(['','\n'])
        yield dict(case_id=i,cipher_text=render(events,False),answer_text=render(other,True))

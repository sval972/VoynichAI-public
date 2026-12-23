"""Independent explicit line/index reconstruction for IID word proposal streams."""
def generate(engine,rng,identities,W,model,ks=None,budget=lambda:None):
    before=rng.bit_generator.state;proposals=[];kept=[];short=[];pending=None
    def word():
        i=len(proposals);proposals.append(engine.sample(rng,1))
        if len(proposals)%100==0:budget()
        return i
    if model=='AMOUNT_CUT':
        for source,k in zip(identities,ks):
            assert 3<=k<=256;begin=len(proposals)
            for _ in range(k):word()
            kept.append(dict(identity=source,start=begin,stop=len(proposals),line=' '.join(x['line'] for x in proposals[begin:])))
    else:
        first=word();text=proposals[first]['line'];n=1;end=first+1
        while True:
            nextindex=word();nexttext=proposals[nextindex]['line']
            if len(text)+len(nexttext)+1>W:
                row=dict(start=first,stop=end,line=text)
                if n<3:short.append(row)
                else:kept.append(dict(identity=identities[len(kept)],**row))
                assert len(short)+len(kept)<=10*len(identities)+10
                if len(kept)==len(identities):pending=nextindex;break
                first=nextindex;text=nexttext;n=1;end=first+1
            else:text+=' '+nexttext;n+=1;end=nextindex+1;assert n<=256
    return dict(proposals=proposals,kept=kept,short=short,terminal_pending=pending,rng_before=before,rng_after=rng.bit_generator.state,emitted_lines=len(kept)+len(short))

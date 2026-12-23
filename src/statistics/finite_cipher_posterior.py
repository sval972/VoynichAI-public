"""Exhaustive, normalized two-letter toy; no manuscript or natural-language claim."""
from fractions import Fraction as F
from itertools import product

ALPHABET='ab'
CODES={'a':{'0':F(1,2),'1':F(1,4),'00':F(1,4)},
       'b':{'0':F(1,2),'11':F(1,2)},
       'aa':{'00':F(1,2),'01':F(1,2)},
       'ab':{'0':F(1,4),'10':F(3,4)},
       'ba':{'1':F(1,3),'01':F(2,3)},
       'bb':{'11':F(1,2),'00':F(1,2)}}
MODEL_NAMES=('A','RENAMED_A','UNIFORM')
Q=F(17,36)

def models():
    pair={'a':{'a':F(3,4),'b':F(1,4)},'b':{'a':F(1,4),'b':F(3,4)}}
    return {'A':dict(start={'a':F(2,3),'b':F(1,3)},transition=pair),
            'RENAMED_A':dict(start={'a':F(1,3),'b':F(2,3)},transition={a:dict(r) for a,r in pair.items()}),
            'UNIFORM':dict(start={'a':F(1,2),'b':F(1,2)},transition={a:{b:F(1,2) for b in ALPHABET} for a in ALPHABET})}

def probability_row(row,keys):
    if not isinstance(row,dict) or set(row)!=set(keys) or any(isinstance(v,bool) or not isinstance(v,(int,F)) or not 0<v<=1 for v in row.values()) or sum(row.values(),F(0))!=1:raise ValueError('complete positive normalized exact probability row')

def check_model(model):
    if not isinstance(model,dict) or set(model)!={'start','transition'} or set(model['transition'])!=set(ALPHABET):raise ValueError('declared two-letter first-order model')
    probability_row(model['start'],ALPHABET)
    for row in model['transition'].values():probability_row(row,ALPHABET)

def check_codes(codes):
    required=set(ALPHABET)|{''.join(p) for p in product(ALPHABET,repeat=2)}
    if not isinstance(codes,dict) or set(codes)!=required:raise ValueError('complete unary/binary code rows')
    for row in codes.values():
        if not isinstance(row,dict) or not row or any(not isinstance(g,str) or not 1<=len(g)<=2 or set(g)-set('01') for g in row):raise ValueError('one/two binary glyph characters')
        probability_row(row,row)

def check_length(length):
    if type(length)is not int or not 1<=length<=4:raise ValueError('bounded literal toy length1..4')

def packet(glyphs,mask):
    tokens=[glyphs[0]]
    for i,g in enumerate(glyphs[1:]):
        if mask&(1<<i):tokens.append(g)
        else:tokens[-1]+=g
    return tuple(tokens)

def splits(text):
    if not text:return [((),F(1))]
    if len(text)==1:return [((text,),F(1))]
    return [((text[:1],)+tail,Q*p) for tail,p in splits(text[1:])]+[((text[:2],)+tail,(1-Q)*p) for tail,p in splits(text[2:])]

def latent(model,length,key,rate,codes=CODES):
    check_model(model);check_codes(codes);check_length(length)
    if not isinstance(key,(tuple,list)) or any(type(i)is not int for i in key) or sorted(key)!=[0,1]:raise ValueError('two-letter complete literal key')
    if isinstance(rate,bool) or not isinstance(rate,(int,F)) or not 0<=rate<=1:raise ValueError('exact boundary-loss probability')
    inverse=[None]*2
    for i,j in enumerate(key):inverse[j]=i
    out={}
    for chars in product(ALPHABET,repeat=length):
        text=''.join(chars);p=model['start'][text[0]]
        for a,b in zip(text,text[1:]):p*=model['transition'][a][b]
        basis=''.join(ALPHABET[inverse[ALPHABET.index(a)]] for a in text)
        for parts,component in splits(basis):
            for choices in product(*(codes[c].items() for c in parts)):
                glyphs=tuple(g for g,w in choices);w=p*component
                for g,cw in choices:w*=cw
                for mask in range(1<<(len(glyphs)-1)):
                    kept=mask.bit_count();joint=w*(1-rate)**kept*rate**(len(glyphs)-1-kept)
                    if not joint:continue
                    obs=packet(glyphs,mask);row=out.setdefault(obs,{});mass,best,bestcount,count=row.get(text,(F(0),F(0),0,0))
                    if joint>best:best=joint;bestcount=1
                    elif joint==best:bestcount+=1
                    row[text]=(mass+joint,best,bestcount,count+1)
    return out

def observations(length):
    check_length(length)
    for n in range(1,2*length+1):
        for chars in product('01',repeat=n):
            for mask in range(1<<(n-1)):yield packet(chars,mask)

def background(obs,length):
    check_length(length)
    if not isinstance(obs,tuple) or not obs or any(not isinstance(t,str) or not t or set(t)-set('01') for t in obs):return F(0)
    n=sum(map(len,obs))
    if not 1<=n<=2*length:return F(0)
    return F(1,2*length)*F(1,2**n)*F(1,2**(n-1))

def posterior(distributions,obs,length):
    if not isinstance(distributions,dict) or set(distributions)!=set(MODEL_NAMES) or any(not isinstance(v,(tuple,list)) or len(v)!=2 or any(not isinstance(d,dict) for d in v) for v in distributions.values()):raise ValueError('three declared model distributions, two key distributions each')
    if not background(obs,length):raise ValueError('observation outside declared finite background support')
    evidence={};bytext={};bestpath=F(0);besttexts=set();local=[];keyposts={}
    for model in MODEL_NAMES:
        keymass=[]
        for keyindex,dist in enumerate(distributions[model]):
            values=dist.get(obs,{});mass=sum((r[0] for r in values.values()),F(0));keymass.append(mass)
            if values:
                pb=max(r[1] for r in values.values());pm=max(r[0] for r in values.values());pathtexts=sorted(t for t,r in values.items() if r[1]==pb);modetexts=sorted(t for t,r in values.items() if r[0]==pm);local.append(dict(model=model,key_index=keyindex,likelihood=mass,best_path_weight=pb,best_path_plaintexts=pathtexts,largest_plaintext_mass=pm,mode_plaintexts=modetexts,path_and_string_modes_disjoint=not set(pathtexts)&set(modetexts)))
            for text,r in values.items():
                bytext[text]=bytext.get(text,F(0))+r[0]/8;p=r[1]/8
                if p>bestpath:bestpath=p;besttexts={text}
                elif p==bestpath:besttexts.add(text)
        evidence[model]=sum(keymass,F(0))/2;keyposts[model]=[v/sum(keymass,F(0)) for v in keymass] if sum(keymass,F(0)) else None
    evidence['BACKGROUND']=background(obs,length);marginal=sum(evidence.values(),F(0))/4;post={m:v/4/marginal for m,v in evidence.items()};family=sum(bytext.values(),F(0));plain={t:v/family for t,v in sorted(bytext.items())} if family else None;mode=max(bytext.values(),default=F(0));top=sorted(t for t,v in bytext.items() if v==mode);decision='REFUSE' if post['BACKGROUND']>=F(3,4) else 'FAMILY_SUPPORT' if post['BACKGROUND']<=F(1,4) else 'AMBIGUOUS'
    return dict(tokens=list(obs),evidence=evidence,marginal_probability=marginal,model_posterior=post,key_posterior_given_model=keyposts,plaintext_posterior_given_family=plain,most_probable_plaintexts=top,unique_plaintext_mode=len(top)==1,best_hidden_path_plaintexts=sorted(besttexts),path_and_string_modes_disjoint=bool(family) and not set(top)&besttexts,known_model_key_decisions=local,decision=decision,family_posterior=1-post['BACKGROUND'],probability_scope='fully normalized finite toy with declared length, models, keys and background; no native or semantic probability')

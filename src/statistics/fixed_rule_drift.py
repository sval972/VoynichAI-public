"""Generated lossless code with fixed latent-state rule; no historical inference."""
from fractions import Fraction as F
WORDS=('aaa','aab','aba','abb','bbb')
TRANSITION=((F(3,4),F(1,4)),(F(1,8),F(7,8)))
EMISSION=((F(4,20),F(4,20),F(4,20),F(6,20),F(2,20)),(F(3,20),F(4,20),F(5,20),F(6,20),F(2,20)))
INITIALS={'topic0':(F(1),F(0)),'stationary':(F(1,3),F(2,3))}

def validate_probability(p):
    if not isinstance(p,(list,tuple)) or not p or any(isinstance(v,bool) or not isinstance(v,(int,F)) or v<0 for v in p) or sum(p)!=1:raise ValueError('exact probability vector')
    return tuple(map(F,p))

def code(words=WORDS):
    if not isinstance(words,(list,tuple)) or not words or any(not isinstance(w,str) or not w for w in words) or len(set(words))!=len(words) or len({len(w) for w in words})!=1:raise ValueError('distinct fixed-length codewords')
    return tuple(words),{w:i for i,w in enumerate(words)}

def encode(packet,words=WORDS):
    words,_=code(words)
    if not isinstance(packet,(list,tuple)) or any(type(i)is not int or not 0<=i<len(words) for i in packet):raise ValueError('literal payload IDs')
    return ''.join(words[i] for i in packet)

def decode(stream,words=WORDS):
    words,inverse=code(words);size=len(words[0])
    if not isinstance(stream,str) or len(stream)%size:raise ValueError('whole fixed-size packets')
    chunks=[stream[i:i+size] for i in range(0,len(stream),size)]
    if any(w not in inverse for w in chunks):raise ValueError('unknown codeword')
    return [inverse[w] for w in chunks]

def graph(words=WORDS):
    words,_=code(words);edges=[(i,j) for i in range(len(words)) for j in range(i+1,len(words)) if sum(a!=b for a,b in zip(words[i],words[j]))==1]
    neighbors={i:set() for i in range(len(words))}
    for i,j in edges:neighbors[i].add(j);neighbors[j].add(i)
    seen={0};front=[0]
    while front:
        i=front.pop()
        for j in neighbors[i]-seen:seen.add(j);front.append(j)
    return dict(edges=[list(e) for e in edges],degrees=[len(neighbors[i]) for i in range(len(words))],connected=len(seen)==len(words))

def state(initial,n):
    initial=validate_probability(initial)
    if len(initial)!=2 or type(n)is not int or n<0:raise ValueError('two states/literal time')
    p=F(2,3)+(initial[1]-F(2,3))*F(5,8)**n
    return (1-p,p)

def mean_state(initial,N):
    initial=validate_probability(initial)
    if len(initial)!=2 or type(N)is not int or N<1:raise ValueError('two states/literal positive prefix')
    p=F(2,3)+(initial[1]-F(2,3))*(1-F(5,8)**N)/(N*(1-F(5,8)))
    return (1-p,p)

def statistics(p,words=WORDS):
    p=validate_probability(p)
    if len(p)!=2:raise ValueError('two topic weights')
    words,_=code(words)
    if len(words)!=5:raise ValueError('five fixed payload labels')
    freq=[sum(p[z]*EMISSION[z][i] for z in range(2)) for i in range(5)];g=graph(words);d=g['degrees'];dm=F(sum(d),5);fm=F(sum(freq),5)
    cov=sum((F(x)-dm)*(y-fm) for x,y in zip(d,freq))/5;dv=sum((F(x)-dm)**2 for x in d)/5;fv=sum((x-fm)**2 for x in freq)/5
    return dict(topic_probability=list(p),word_probabilities=freq,graph=g,degree_mean=dm,degree_variance=dv,frequency_variance=fv,degree_frequency_covariance=cov,degree_frequency_correlation_squared=cov**2/(dv*fv),expected_symbol_counts={c:sum(freq[i]*w.count(c) for i,w in enumerate(words)) for c in sorted(set(''.join(words)))},population_not_finite_sample=True)

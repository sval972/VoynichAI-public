"""Explicit local-window and marginal-count comparisons; no inferred glyph mapping."""
from bisect import bisect_right
from collections import Counter,defaultdict
import hashlib,json,math,random,statistics
from src.statistics.character_entropy import entropy

BASE_SEED=20260930

def rng_for(namespace,panel,replicate):
    data=f'{BASE_SEED}|{namespace}|{panel}|{replicate}'.encode()
    return random.Random(int.from_bytes(hashlib.sha256(data).digest()[:16],'big'))

def fingerprint(segments):
    return hashlib.sha256(json.dumps(segments,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest()

def token_lines(segments):
    return [[t for t in s.split(' ') if t] for s in segments]

def gram_counts(segments):
    return [Counter(s[i:i+n] for s in segments for i in range(max(0,len(s)-n+1))) for n in [1,2,3]]

def profile_counts(counts):
    if len(counts)!=3 or any(not c for c in counts):raise ValueError('Need all three positive-order samples')
    h1,h2,h3=[entropy(list(c.values())) for c in counts]
    contexts=Counter()
    for pair,n in counts[1].items():
        if len(pair)!=2:raise ValueError('Expected bigram codepoint units')
        contexts[pair[0]]+=n
    n2=sum(counts[1].values())
    conditional=-math.fsum(n/n2*math.log2(n/contexts[pair[0]]) for pair,n in counts[1].items())
    return {'H1':h1,'H2':h2,'H3':h3,'h2_difference':h2-h1,'h3_difference':h3-h2,
        'h2_paired_context':conditional,'observed_alphabet':len(counts[0]),
        'N1':sum(counts[0].values()),'N2':n2,'N3':sum(counts[2].values()),
        'space_fraction':counts[0].get(' ',0)/sum(counts[0].values())}

class WindowPool:
    def __init__(self,segments,width=32):
        if width<3:raise ValueError('Width must support trigrams')
        self.width=width;self.segments=[];self.cumulative=[];n=0
        for idx,text in enumerate(segments):
            count=len(text)-width+1
            if count>0:
                self.segments.append((idx,text));n+=count;self.cumulative.append(n)
        self.size=n
        if not n:raise ValueError('No valid local windows')
    def at(self,index):
        if not 0<=index<self.size:raise IndexError(index)
        k=bisect_right(self.cumulative,index)
        start=index-(self.cumulative[k-1] if k else 0)
        original,text=self.segments[k]
        return text[start:start+self.width],(original,start)
    def sample(self,n,rng):
        selected=[self.at(rng.randrange(self.size)) for _ in range(n)]
        return [v[0] for v in selected],[v[1] for v in selected]

def occurrence_pools(lines):
    tokens=[t for line in lines for t in line]
    if any(not t or ' ' in t for t in tokens):raise ValueError('Need nonempty complete tokens')
    return [[t[i:i+n] for t in tokens for i in range(max(0,len(t)-n+1))] for n in [1,2,3]]

def rarefy(pools,n,rng):
    return [[pool[i] for i in rng.sample(range(len(pool)),n)] for pool in pools]

def quantile(values,q):
    values=sorted(values);x=(len(values)-1)*q;lo=math.floor(x);hi=math.ceil(x)
    return values[lo]*(hi-x)+values[hi]*(x-lo) if lo!=hi else values[lo]

def token_profile(tokens):
    if len(tokens)<2 or any(not t for t in tokens):raise ValueError('Need at least two nonempty tokens')
    lengths=[len(t) for t in tokens];counts=Counter(tokens);n=len(tokens)
    return {'token_count':n,'mean_length':statistics.mean(lengths),'sd_length':statistics.pstdev(lengths),
        'length_q10':quantile(lengths,.1),'length_q50':quantile(lengths,.5),'length_q90':quantile(lengths,.9),
        'type_token_ratio':len(counts)/n,'collision_probability':sum(c*(c-1) for c in counts.values())/(n*(n-1))}

def sample_panels(segments,namespace,replicate):
    lines=token_lines(segments);tokens=[t for line in lines for t in line]
    wp=WindowPool(segments);pools=occurrence_pools(lines)
    return sample_prepared(wp,pools,tokens,namespace,replicate)

def sample_prepared(wp,pools,tokens,namespace,replicate):
    windows,positions=wp.sample(64,rng_for(namespace,'windows',replicate))
    sampled=rarefy(pools,512,rng_for(namespace,'within_token',replicate))
    result=[]
    for count in [16,64]:
        result.append({'panel':'windows','budget':32*count,**profile_counts(gram_counts(windows[:count])),
          'distinct_drawn_windows':len(set(positions[:count]))})
    for count in [128,512]:
        result.append({'panel':'within_token','budget':count,**profile_counts([Counter(g[:count]) for g in sampled])})
    selected=rng_for(namespace,'tokens',replicate).sample(range(len(tokens)),256)
    result.append({'panel':'tokens','budget':256,**token_profile([tokens[i] for i in selected])})
    return result

def bijection(segments):
    alphabet=sorted(set(''.join(segments))-{' '})
    mapping={c:chr(0x100000+i) for i,c in enumerate(alphabet)}
    if len(alphabet)>65533:raise ValueError('Alphabet exceeds control namespace')
    return [''.join(' ' if c==' ' else mapping[c] for c in s) for s in segments]

def expand(segments):
    used=set(''.join(segments));code=0xF0000
    while chr(code) in used:code+=1
    if code>0xFFFFD:raise ValueError('No unused expansion marker')
    marker=chr(code)
    return [''.join(c if c==' ' else c+marker for c in s) for s in segments],marker

def decode_expansion(segments,marker):
    result=[]
    for text in segments:
        decoded=[];i=0
        while i<len(text):
            c=text[i]
            if c==' ':decoded.append(c);i+=1
            else:
                if c==marker or i+1>=len(text) or text[i+1]!=marker:raise ValueError('Invalid expansion')
                decoded.append(c);i+=2
        result.append(''.join(decoded))
    return result

class WeightedCharacters:
    def __init__(self,counts):
        self.chars=sorted(counts);total=0;self.cum=[]
        for c in self.chars:total+=counts[c];self.cum.append(total)
        self.total=total
        if not total:raise ValueError('Empty distribution')
    def draw(self,rng):return self.chars[bisect_right(self.cum,rng.randrange(self.total))]

def construct(lines,kind,seed):
    if kind not in ['iid','markov','copy_mutate']:raise ValueError(kind)
    tokens=[t for line in lines for t in line]
    if not tokens or any(not t or ' ' in t for t in tokens):raise ValueError('Bad token input')
    chars=WeightedCharacters(Counter(''.join(tokens)))
    starts=WeightedCharacters(Counter(t[0] for t in tokens));trans=defaultdict(Counter);by_length=defaultdict(list)
    for t in tokens:
        by_length[len(t)].append(t)
        for a,b in zip(t,t[1:]):trans[a][b]+=1
    transition={c:WeightedCharacters(v) for c,v in trans.items()};rng=random.Random(seed);output=[]
    for line in lines:
        history=[];generated=[]
        for template in line:
            n=len(template)
            if kind=='iid':word=''.join(chars.draw(rng) for _ in range(n))
            elif kind=='markov':
                word=starts.draw(rng)
                for _ in range(n-1):word+=transition.get(word[-1],chars).draw(rng)
            else:
                candidates=[t for t in history[-20:] if len(t)==n]
                word=rng.choice(candidates or by_length[n])
                if rng.random()<.5:
                    at=rng.randrange(n);word=word[:at]+chars.draw(rng)+word[at+1:]
            history.append(word);generated.append(word)
        output.append(generated)
    assert [[len(t) for t in line] for line in output]==[[len(t) for t in line] for line in lines]
    return output


def training_views(rows):
    from src.statistics.spacing import apply_policy,POLICIES
    views=defaultdict(list);eligibility=[]
    for row in rows:
        if row['split']!='train':raise ValueError('Non-training text cannot enter E004b views')
        if row['source_id'] not in ['ZL','IT']:raise ValueError('Unsupported witness')
        for policy in POLICIES:
            v=apply_policy(row,policy)
            eligibility.append({'source':row['source_id']+'|'+policy,'locus_id':row['locus_id'],
                'folio_group':row['folio_group'],'split':'train','eligible':v['policy_eligible'],
                'exclusions':'|'.join(v['policy_exclusions'])})
            if v['policy_eligible']:views[row['source_id']+'|'+policy].append((row['locus_id'],v['policy_tokens']))
    return {k:sorted(v) for k,v in views.items()},eligibility

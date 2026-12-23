"""Independent E1174 count/probability/source checks; no original source I/O."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import lgamma,fsum,log
from src.statistics.unconditioned_rows import Base,ALPHABET,START,EOS,SPACE,ALPHA,CAP

class OracleBase(Base):
    def __init__(self,lines,alphabet=ALPHABET,cap=CAP):
        self.alphabet=tuple(alphabet);self.cap=cap;self.first=Counter();self.c0=Counter();self.c1=defaultdict(Counter);self.c2=defaultdict(Counter);self.cache={};self.cdfs={}
        from src.statistics.productive_q_words import integer_cdf
        for line in lines:
            assert line and line[0]!=SPACE and line[-1]!=SPACE and SPACE*2 not in line and set(line)<=set(alphabet)|{SPACE}
            n=len(line.replace(SPACE,''));assert 1<=n<=cap;self.first[line[0]]+=1
            seq=[START,*line,*([EOS] if n<cap else [])]
            for a,b,c in zip(seq,seq[1:],seq[2:]):self.c2[a,b][c]+=1;self.c1[b][c]+=1;self.c0[c]+=1
        assert self.first
        self.first_prob=tuple((F(self.first[u])+F(1,2))/(sum(self.first.values())+F(len(alphabet),2)) for u in alphabet);self.first_cdf=integer_cdf(self.first_prob)
    def row(self,h):
        h=tuple(h)
        if h not in self.cache:
            from src.statistics.productive_q_words import integer_cdf
            opts=self.options(h);c1=self.c1.get(h[-1],{});c2=self.c2.get(h,{});base_total=sum(self.c0.get(u,0) for u in opts);ps=[]
            for u in opts:
                x=(F(self.c0.get(u,0))+F(1,10))/(base_total+F(len(opts),10));x=(F(c1.get(u,0))+20*x)/(sum(c1.values())+20);x=(F(c2.get(u,0))+20*x)/(sum(c2.values())+20);ps.append(x)
            assert sum(ps)==1 and min(ps)>0;self.cache[h]=(opts,tuple(ps));self.cdfs[h]=integer_cdf(ps)
        return self.cache[h]

def counts(line,cap=CAP):
    assert line and not line.startswith(SPACE) and not line.endswith(SPACE) and SPACE*2 not in line
    n=len(line.replace(SPACE,''));assert 1<=n<=cap;seq=[START,*line,*([EOS] if n<cap else [])];rows=defaultdict(Counter)
    for a,b,c in zip(seq,seq[1:],seq[2:]):rows[a,b][c]+=1
    return dict(first=line[0],counts=dict(rows),glyphs=n,K=len(line.split(SPACE)),forced=n==cap)

class GammaDensity:
    def __init__(self,base):self.base=base
    def moment(self,h,c):
        opts,ps=self.base.row(h);n=sum(c.values());terms=[lgamma(ALPHA)-lgamma(ALPHA+n)]
        assert set(c)<=set(opts)
        for u,p in zip(opts,ps):
            k=c.get(u,0)
            if k:terms.append(lgamma(float(ALPHA*p)+k)-lgamma(float(ALPHA*p)))
        return fsum(terms)
    def fixed(self,rows):
        terms=[]
        for h,c in rows.items():
            opts,ps=self.base.row(h);pp=dict(zip(opts,ps));terms.extend(n*log(float(pp[u])) for u,n in c.items())
        return fsum(terms)

def validate_projection(raw,old,split,folds,packet):
    assert len(raw)==5464 and len(packet['dispositions'])==5464
    assert Counter(r['source_id'] for r in raw)==dict(ZL=2817,IT=2647)
    locations={v:{r['source_index']:r for r in rr} for v,rr in packet['frames'].items()};expected_sizes=Counter();oldmaps={v:{r['locus']:r for r in rr} for v,rr in old.items()};seen=set();oldseen={v:set() for v in old}
    for i,r in enumerate(raw):
        assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];identity=(r['source_id'],r['locus_id']);assert identity not in seen;seen.add(identity)
        assert r['source_id'] in ('ZL','IT') and r['transcriber'] in ('',None)
        reasons=sorted(x for x in set(r['line_analysis_exclusions']) if x!='fewer_than_3_strict_tokens');v=r['source_id']+'_EVA';d=packet['dispositions'][i]
        expected=dict(source_row_index=i,source_id=r['source_id'],locus=r['locus_id'],page=r['page'],group=r['folio_group'],original_exclusions=list(r['line_analysis_exclusions']),retained_exclusions=reasons,original_flags=list(r['flags']),original_inline_annotations=list(r.get('inline_annotations',[])),original_source_pointer={k:r.get(k) for k in ('source_sha256','source_line_start','source_line_end')})
        if reasons:
            assert d==dict(expected,status='OLD_EXCLUSIONS') and i not in locations[v];continue
        assert r['locus_type'] in ('P0','P1') and not r['flags'] and not r['invalid_locus'] and r['alphabet'] in ('Eva-','EvaT')
        tokens=tuple(r['strict_tokens']);assert tokens and all(t and set(t)<=set(ALPHABET) for t in tokens)
        assert tuple(r['boundaries'])==('certain',)*(len(tokens)-1);short=len(tokens)<3;assert short==('fewer_than_3_strict_tokens' in r['line_analysis_exclusions'])
        n=sum(len(t) for t in tokens);assert 1<=n<=CAP;expected_sizes[v]+=1;link=None
        if not short:
            o=oldmaps[v][r['locus_id']];oldseen[v].add(r['locus_id']);assert (o['page'],o['group'],o['fold'],o['K'],o['glyphs'],tuple(o['line'].split(SPACE)))==(r['page'],r['folio_group'],folds[r['folio_group']],len(tokens),n,tokens);link=o['source_index']
        expected_frame=dict(source_index=i,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=folds[r['folio_group']],line=SPACE.join(tokens),K=len(tokens),glyphs=n,source_id=r['source_id'],analysis_role='train',old_source_index=link)
        assert locations[v][i]==expected_frame and d==dict(expected,status='ADMITTED',K=len(tokens),sole_min3_exemption=short)
    support={}
    for v,rr in packet['frames'].items():
        assert len(rr)==expected_sizes[v] and len(locations[v])==len(rr) and oldseen[v]==set(oldmaps[v])
        short=[r for r in rr if r['K']<3];gs={r['group'] for r in rr};sg={r['group'] for r in short};fc={str(f):sum(r['fold']==f for r in rr) for f in range(5)}
        support[v]=dict(lines=len(rr),groups=len(gs),short_lines=len(short),short_groups=len(sg),fold_counts=fc,old_subset_exact=True,ready=len(rr)>=200 and len(gs)>=20 and min(fc.values())>0)
    assert support==packet['support'] and packet['ready']==all(s['ready'] for s in support.values());return True

class OracleSampler:
    """Independent first/CDF/context traversal with the same ticket RNG contract."""
    def __init__(self,base,mode):
        assert mode in ('GLOBAL','GROUP');self.base=base;self.mode=mode;self.events={};self.counters={}
    @staticmethod
    def choose(rng,cdf):
        values,total=cdf;r=rng.randrange(total)
        for i,v in enumerate(values):
            if r<v:return i
        raise ArithmeticError('CDF endpoint')
    def sample(self,rng):
        first=self.base.alphabet[self.choose(rng,self.base.first_cdf)];result=first;n=1;previous=START;last=first
        while n<self.base.cap:
            h=(previous,last);options,_=self.base.row(h)
            if self.mode=='GLOBAL':from_prior=True;ticket=None
            else:
                previous_events=self.events.get(h,[]);ticket=rng.randrange(20+len(previous_events));from_prior=ticket<20
            u=options[self.choose(rng,self.base.cdfs[h])] if from_prior else previous_events[ticket-20]
            if self.mode!='GLOBAL':
                self.events.setdefault(h,[]).append(u);self.counters.setdefault(h,Counter())[u]+=1;assert len(self.events[h])==sum(self.counters[h].values())
            if u==EOS:return dict(line=result,glyphs=n,K=len(result.split(SPACE)),forced=False)
            result+=u;n+=int(u!=SPACE);previous,last=last,u
        return dict(line=result,glyphs=n,K=len(result.split(SPACE)),forced=True)

from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E328_control_spec import ALPHABET,ALPHA,STRENGTH,ROLES,TOY,MAPPINGS
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E328/v1');reg=load('data/metadata/E328_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E328_backoff_surface_qualification_v1');assert load(R/'fixtures.json')==dict(tests=16,failures=0,errors=0,pass_=True)
def expand(x,mp):
    y='';compressed=set()
    for ch in x:
        if ch in mp:compressed.add(len(y))
        y+=mp.get(ch,ch)
    return y,compressed
def slots(y,mp):
    rows=[];i=0
    while i<len(y):
        match=[(alias,p) for alias,p in mp.items() if y[i:i+len(p)]==p]
        if not match:i+=1;continue
        assert len(match)==1;alias,p=match[0];end=i+len(p);rows.append((i,end,p,alias,'START' if i==0 else 'INNER',y[end] if end<len(y) else '$'));i=end
    return rows
totals=dict(complete_words=0,surviving_prefixes=0,conditional_contexts=0,variants=0);finite=[]
for name,mp in MAPPINGS.items():
    alphabet=''.join(c for c in ALPHABET if c not in mp);options=alphabet+'$';c2=defaultdict(Counter);c1=defaultdict(Counter);c0=defaultdict(Counter);channel=defaultdict(Counter);pooled=defaultdict(Counter);N=0
    for x,role in TOY:
        y,compressed=expand(x,mp);padded='^^'+y+'$'
        for j in range(2,len(padded)):
            ch=padded[j];c2[role,padded[j-2:j]][ch]+=1;c1[role,padded[j-1]][ch]+=1;c0[role][ch]+=1;N+=1
        for begin,end,p,alias,pos,nxt in slots(y,mp):flag=begin in compressed;channel[role,p,pos,nxt][flag]+=1;pooled[p][flag]+=1
    bound=ALPHA/(N+len(options)*ALPHA)*(STRENGTH/(N+STRENGTH))**2
    expected=dict(name=name,raw_alphabet=ALPHABET,canonical_alphabet=alphabet,options=options,total_training_characters=N,alpha=ALPHA,strength=STRENGTH,stop_lower_bound=bound,counts2=[dict(role=r,context=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(c2.items())],counts1=[dict(role=r,previous=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(c1.items())],counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(c0.items())],channel=[dict(role=r,piece=p,position=z,next=c,uncompressed=v.get(False,0),compressed=v.get(True,0)) for (r,p,z,c),v in sorted(channel.items())],pooled_channel=[dict(piece=p,uncompressed=v.get(False,0),compressed=v.get(True,0)) for p,v in sorted(pooled.items())]);assert load(R/f'{name}_model.json')==encode(expected)
    def nextp(role,ctx,ch):
        u=c0.get(role,{});p=(u.get(ch,0)+ALPHA)/(sum(u.values())+len(options)*ALPHA)
        v=c1.get((role,ctx[-1]),{});p=(v.get(ch,0)+STRENGTH*p)/(sum(v.values())+STRENGTH)
        v=c2.get((role,ctx),{});return (v.get(ch,0)+STRENGTH*p)/(sum(v.values())+STRENGTH)
    def probability(y,role,stop=True):
        padded='^^'+y+('$' if stop else '');p=F(1)
        for j in range(2,len(padded)):p*=nextp(role,padded[j-2:j],padded[j])
        return p
    def variants(y,role):
        sites=slots(y,mp);out=[]
        for flags in product((False,True),repeat=len(sites)):
            surface='';weight=F(1);at=0
            for (begin,end,p,alias,pos,nxt),flag in zip(sites,flags):
                counts=channel.get((role,p,pos,nxt),pooled.get(p,{}));q=F(2*counts.get(True,0)+1,2*sum(counts.values())+2)
                surface+=y[at:begin]+(alias if flag else p);weight*=q if flag else 1-q;at=end
            surface+=y[at:];assert expand(surface,mp)[0]==y;out.append((surface,weight))
        assert sum(p for x,p in out)==1 and len({x for x,p in out})==len(out)
        return out
    contexts=['^^']+['^'+c for c in alphabet]+[''.join(c) for c in product(alphabet,repeat=2)];saved=readgz(R/f'{name}_contexts.jsonl.gz');at=0
    for role in ROLES:
        for ctx in contexts:
            row=tuple(nextp(role,ctx,c) for c in options);assert sum(row,F())==1 and row[-1]>=bound;assert saved[at]==encode(dict(role=role,context=ctx,probabilities=row));at+=1;totals['conditional_contexts']+=1
    assert at==len(saved);words=readgz(R/f'{name}_words.jsonl.gz');prefixes=readgz(R/f'{name}_prefixes.jsonl.gz');wa=pa=0
    for role in ROLES:
        mass=F();survival=F()
        for n in range(4):
            for chars in product(alphabet,repeat=n):
                y=''.join(chars);canonical=probability(y,role);vv=variants(y,role);rows=[dict(surface=x,channel_probability=p,total_probability=canonical*p,E263_channel_probability=p) for x,p in vv]
                assert words[wa]==encode(dict(role=role,canonical=y,canonical_probability=canonical,variants=rows));wa+=1;mass+=canonical;totals['complete_words']+=1;totals['variants']+=len(vv)
        for chars in product(alphabet,repeat=4):
            y=''.join(chars);p=probability(y,role,False);assert prefixes[pa]==encode(dict(role=role,prefix=y,probability=p));pa+=1;survival+=p;totals['surviving_prefixes']+=1
        assert mass+survival==1;finite.append(dict(name=name,role=role,complete_mass_through3=mass,surviving_prefix_mass_at4=survival,total=mass+survival))
    assert wa==len(words) and pa==len(prefixes);dump(R/'audit_progress.json',dict(models_checked=list(MAPPINGS).index(name)+1,**totals,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert (totals['complete_words'],totals['surviving_prefixes'],totals['conditional_contexts'])==(1198,4640,254) and readgz(R/'finite_mass_checks.jsonl.gz')==encode(finite)
s=load(R/'summary.json');assert all(s[k]==v for k,v in totals.items()) and s['no_native_scoring'] and s['registration_sha256']==sha('data/metadata/E328_preregistration.json');pred=dict(all1198_complete_4640_prefixes_counts_exact=True,all254_rows_10_mass_identities_channel_preimages_16_fixtures_valid=True,old_E263_channel_and_inputs_preserved=True,operational_300seconds_peak512MiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<512*2**20);assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values());numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),**totals,finite_mass_identities=10,scientific_fixtures=16,independent_count_loops_bitmask_variants_no_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',**totals))

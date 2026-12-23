from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E224/v1');reg=load('data/metadata/E224_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_fixed_rule_drift'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 14 tests' in q.stderr
words=('aaa','aab','aba','abb','bbb');T=((F(3,4),F(1,4)),(F(1,8),F(7,8)));E=((F(1,5),F(1,5),F(1,5),F(3,10),F(1,10)),(F(3,20),F(1,5),F(1,4),F(3,10),F(1,10)));initials={'topic0':(F(1),F(0)),'stationary':(F(1,3),F(2,3))}
assert all(sum(row)==1 and all(x>=0 for x in row) for row in (*T,*E,*initials.values()))
packets=load(O/'packets.json');expected=[]
for n in range(5):
    for packet in product(range(5),repeat=n):
        text=''.join(words[i] for i in packet);inverse={w:i for i,w in enumerate(words)};decoded=[inverse[text[i:i+3]] for i in range(0,len(text),3)]
        expected.append(dict(packet=list(packet),encoded=text,decoded=decoded,exact=list(packet)==decoded))
assert packets==expected and len(packets)==781
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):new.append(min(new[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]
def moments(p,ww):
    freq=[p[0]*E[0][i]+p[1]*E[1][i] for i in range(5)];edges=[[i,j] for i in range(5) for j in range(i+1,5) if distance(ww[i],ww[j])==1];d=[sum(i in e for e in edges) for i in range(5)];assert d==[2,2,2,3,1]
    reach={0}
    while True:
        more={v for e in edges if set(e)&reach for v in e};new=reach|more
        if new==reach:break
        reach=new
    dm=sum(map(F,d))/5;fm=sum(freq)/5;cov=sum(F(d[i])*freq[i] for i in range(5))/5-dm*fm;dv=sum(F(x)**2 for x in d)/5-dm**2;fv=sum(x*x for x in freq)/5-fm**2;r2=cov*cov/(dv*fv)
    assert cov==F(1,25) and r2>=F(9,10)
    return dict(topic_probability=list(p),word_probabilities=freq,graph=dict(edges=edges,degrees=d,connected=len(reach)==5),degree_mean=dm,degree_variance=dv,frequency_variance=fv,degree_frequency_covariance=cov,degree_frequency_correlation_squared=r2,expected_symbol_counts={c:sum(freq[i]*ww[i].count(c) for i in range(5)) for c in sorted(set(''.join(ww)))},population_not_finite_sample=True)
statecache={};prefixcache={};paths=0
for name,initial in initials.items():
    # Independent full hidden-state paths, no closed form or production import.
    for n in range(13):
        total=[F(0),F(0)]
        for path in product(range(2),repeat=n+1):
            w=initial[path[0]]
            for a,b in zip(path,path[1:]):w*=T[a][b]
            total[path[-1]]+=w;paths+=1
        assert sum(total)==1;statecache[name,n]=tuple(total)
    p=initial;prefix=[F(0),F(0)]
    for n in range(1001):
        if n in range(13):assert tuple(p)==statecache[name,n]
        if n in (100,1000):statecache[name,n]=tuple(p)
        for z in range(2):prefix[z]+=p[z]
        N=n+1
        if N in [*range(1,13),100,1000]:prefixcache[name,N]=tuple(v/N for v in prefix)
        p=tuple(sum(p[a]*T[a][b] for a in range(2)) for b in range(2))
assert paths==32764
positions=load(O/'position_rows.json');prefixes=load(O/'prefix_rows.json');assert len(positions)==60 and len(prefixes)==56
for rows,field,cache in ((positions,'time',statecache),(prefixes,'prefix_length',prefixcache)):
    for row in rows:
        ww=words if row['alphabet']=='original' else tuple(''.join('a' if c=='b' else 'b' for c in w) for w in words)
        expected=moments(cache[row['initial'],row[field]],ww);assert row['result']==serialize(expected)
    assert len({(r['alphabet'],r['initial'],r[field]) for r in rows})==len(rows)
times=[*range(13),100,1000]
for a,b in zip(times,times[1:]):
    assert statecache['topic0',b][1]>statecache['topic0',a][1]
    assert statecache['stationary',a]==statecache['stationary',b]==initials['stationary']
assert all(r['result']['graph']['connected'] for r in positions+prefixes)
fixed=load(O/'fixed_model.json');assert fixed==serialize(dict(words=list(words),transitions=T,emissions=E,initials=initials,time_homogeneous=True,lossless_payload_not_natural_language=True))
gates=dict(all_packets_lossless=True,graph_degree_alphabet_invariance=True,closedforms_match_paths_recurrence=True,nonstationary_drift_stationary_constant=True,positive_covariance_correlation_bound=True,all_prefix_moments_exact=True)
dump(O/'summary.json',dict(gates=gates,joint_generated_control=all(gates.values()),packets=781,positions=60,prefixes=56,hidden_state_paths=32764,covariance=[1,25],minimum_squared_correlation=[9,10],fixed_code_transition_emissions=True,nonstationary_initial_not_stationary_source=True,population_not_finite_sample_measurement=True,source_free=True,no_native_or_paper_replication=True))
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=14,production_model_not_imported=True,independent_literal_code_and_full_edit_graph=True,independent_type_moments=True,hidden_state_paths=32764,long_recurrence_exact=True,all116rows_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))

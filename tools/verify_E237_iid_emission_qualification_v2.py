from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,json,time,subprocess,csv,ast
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.iid_code_emissions import finite_fuse
O=Path('results/E237/v1');reg=load('data/metadata/E237_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
amend=load('data/metadata/E237_verifier_amendment_v2.json')
for p,h in {**amend['code'],**amend['inputs'],**amend['unchanged_primary_outputs']}.items():assert sha(p)==h
assert not (O/'validation_v2.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_iid_code_emissions','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph','tests.test_component_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 77 tests' in q.stderr,(q.stdout,q.stderr)
book={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']};em={('x','a'):F(1),('x','b'):F(1,2),('y','b'):F(1,3),('xx','b'):F(1,6),('xx','aa'):F(1),('xy','ab'):F(1)}
models=[]
for name,start,pair in [('uniform',{'a':F(1),'b':F(1)},{p:F(1) for p in product('ab',repeat=2)}),('a_favored',{'a':F(2),'b':F(1,2)},{('a','a'):F(3,2),('a','b'):F(1,3),('b','a'):F(2,5),('b','b'):F(5,4)}),('b_favored',{'a':F(1,2),'b':F(2)},{('a','a'):F(5,4),('a','b'):F(2,5),('b','a'):F(1,3),('b','b'):F(3,2)})]:
    for order in (2,3):
        tri={p:(F(1) if name=='uniform' else F((sum((i+1)*(ord(a)-97) for i,a in enumerate(p))%5)+1,3) if name=='a_favored' else F(3,(sum((i+1)*(ord(a)-97) for i,a in enumerate(p))%5)+1)) for p in product('ab',repeat=3)}
        models.append((name,order,start,pair,None if order==2 else tri))
singles=[[]]+[[''.join(p)] for n in range(1,7) for p in product('xy',repeat=n)];small=[''.join(p) for n in range(1,4) for p in product('xy',repeat=n)];queries=singles+[[a,b] for a in small for b in small];assert len(queries)==323

def edges(tokens,rate,component,emission):
    n=sum(len(t)+1 for t in tokens);out=[[] for _ in range(n+1)];off=0
    for ti,text in enumerate(tokens):
        end=off+len(text)
        for i in range(len(text)):
            for glyph,values in book.items():
                if not text.startswith(glyph,i):continue
                dest=off+i+len(glyph)
                for p in values:
                    ch=F(1)
                    if component:
                        ch=(F(1) if dest==n-1 else F(17,36)) if len(p)==1 else F(19,36)
                        if dest<end:ch*=rate
                    if emission:ch*=em[glyph,p]
                    if ch:out[off+i].append((dest,p,ch))
        ch=1-rate if component and ti<len(tokens)-1 else F(1)
        if ch:out[end].append((end+1,'',ch))
        off=end+1
    return out,n

def context(h,p,model):
    name,order,start,pair,tri=model;weight=F(1)
    for a in p:
        weight*=start[a] if not h else pair[h[-1],a] if order==2 or len(h)==1 else tri[h[-2],h[-1],a]
        h=(h+a)[-(order-1):]
    return weight,h

def oracle(tokens,rate,component,emission,model):
    node,n=edges(tokens,rate,component,emission);paths=[];reach=[set() for _ in node];reach[0].add('')
    for i in range(n):
        for h in reach[i]:
            for dest,p,ch in node[i]:reach[dest].add((h+p)[-(model[1]-1):])
    def walk(i,plain,h,w):
        if i==n:paths.append((plain,w));return
        for dest,p,ch in node[i]:
            f,last=context(h,p,model);walk(dest,plain+p,last,w*f*ch)
    walk(0,'','',F(1));count=len(paths);total=sum((v for p,v in paths),F(0));best=max((v for p,v in paths),default=None);winners=[p for p,v in paths if v==best];lo=min(winners,default=None);hi=max(winners,default=None);S=sum((v for p,v in paths if p==lo),F(0))
    return dict(tokens=tokens,paths=count,total_weight=total,best_path_weight=best,best_paths=len(winners),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=S,selected_stream_conditional_mass=S/total if count else None),sum(map(len,reach)),count

records=0;oldmatches=0;literalpaths=0
for mi,model in enumerate(models):
    data=load(O/'grid'/f'{mi:02d}.json');i=0
    for rate in (F(0),F(3,100),F(1)):
        for component in (False,True):
            name,order,start,pair,tri=model;old=SparseTrigramChannelGraph(book,start,pair,rate,tri,enabled=component)
            for emission in (False,True):
                for qi,tokens in enumerate(queries):
                    result,reachable,paths=oracle(tokens,rate,component,emission,model);record=data[i];i+=1;fields=dict(record['result']);fields.pop('score_scope')
                    assert (record['model_index'],record['query_index'],record['rate'],record['component_enabled'],record['emission_enabled'])==(mi,qi,serialize(rate),component,emission)
                    assert fields==serialize(result) and record['reachable_states']==reachable
                    if not emission:
                        prior=old.parse(tokens);prior.pop('score_scope');assert fields==serialize(prior);oldmatches+=1
                    records+=1;literalpaths+=paths
    assert i==len(data)
    dump(O/'audit_progress_v2.json',dict(models=mi+1,records=records,literal_paths=literalpaths,disabled_old_matches=oldmatches,seconds=time.perf_counter()-begin));print(load(O/'audit_progress_v2.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'audit_incomplete_v2.json',dict(records=records,gates_not_scored=True));sys.exit(2)
assert records==23256 and oldmatches==11628

def forward(tokens,model,target):
    node,n=edges(tokens,F(3,100),True,True);dp=[{} for _ in node];dp[0]['']=(1,F(1),F(1),1)
    for i in range(n):
        for h,(c,m,b,k) in dp[i].items():
            for dest,p,ch in node[i]:
                f,last=context(h,p,model);f*=ch;nc,nm,nb,nk=dp[dest].get(last,(0,F(0),None,0));s=b*f
                if nb is None or s>nb:nb=s;nk=k
                elif s==nb:nk+=k
                dp[dest][last]=(nc+c,nm+m*f,nb,nk)
    final=list(dp[n].values());best=max(x[2] for x in final);values=(sum(x[0] for x in final),sum((x[1] for x in final),F(0)),best,sum(x[3] for x in final if x[2]==best))
    ds=[{} for _ in node];ds[0][0]=F(1)
    for i in range(n):
        for j,m in ds[i].items():
            for dest,p,ch in node[i]:
                if j+len(p)<=len(target) and target.startswith(p,j):
                    f,_=context(target[max(0,j-(model[1]-1)):j],p,model);k=j+len(p);ds[dest][k]=ds[dest].get(k,F(0))+m*f*ch
    return values,ds[n].get(len(target),F(0))
long=load(O/'long.json');assert len(long)==12
for row in long:
    r=row['result'];values,mass=forward(['x'*row['length']],models[row['model_index']],r['selected_plaintext']);assert serialize(values)==[r[k] for k in ('paths','total_weight','best_path_weight','best_paths')] and serialize(mass)==r['selected_stream_weight']

# Independently rebuild the original catalog and six table probabilities, without executing external code.
tree=ast.parse(Path('data/raw/LR007_naibbe/v2_sources/07_naibbe_v2.py').read_text(encoding='utf-8-sig'))
constants={a.targets[0].id:ast.literal_eval(a.value) for a in tree.body if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name) and a.targets[0].id in ('CARD_WEIGHTS','MAX_BIGRAM_RETRIES')}
counts=constants['CARD_WEIGHTS'][True];assert sum(counts.values())==78 and constants['MAX_BIGRAM_RETRIES']==10000
P={t:F(n,78) for t,n in counts.items()};tables=list(counts)
with Path('data/raw/LR007_naibbe/v2_sources/10_references__naibbe_tables.csv').open(encoding='utf-8-sig',newline='') as f:mapping={r['code']:r['glyphs'] for r in csv.DictReader(f)}
uni={v for k,v in mapping.items() if k.startswith('unigram_')};catalog=defaultdict(set);letters='abcdefghijklmnopqrstuvwxyz'
for a,b,t,u in product(letters,letters,tables,tables):
    pc='prefix_'+t+'_'+a;sc='suffix_'+u+'_'+b;glyph=mapping.get(pc,pc)+mapping.get(sc,sc);catalog[glyph].add((pc,sc))
clean=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='clean_line')
pairs=sorted((n.args[0].value,n.args[1].value) for n in ast.walk(clean) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='replace' and len(n.args)==2 and all(isinstance(v,ast.Constant) and isinstance(v.value,str) for v in n.args))
assert pairs==[('J','I'),('K','C'),('W','UU')]
active=''.join(a for a in letters if a.upper() not in {x for x,y in pairs});assert len(active)==23 and list(active)==load('results/E218/v1/letters.json')
E={};A={}
for a,t in product(active,tables):
    glyph=mapping['unigram_'+t+'_'+a];E[glyph,a]=E.get((glyph,a),F(0))+P[t]
for a,b in product(active,repeat=2):
    safe=[]
    for t,u in product(tables,repeat=2):
        pc='prefix_'+t+'_'+a;sc='suffix_'+u+'_'+b;glyph=mapping[pc]+mapping[sc]
        if glyph not in uni and catalog[glyph]=={(pc,sc)}:safe.append((glyph,P[t]*P[u]))
    acceptance=sum((v for g,v in safe),F(0));assert acceptance>0;A[a+b]=acceptance
    for g,v in safe:E[g,a+b]=E.get((g,a+b),F(0))+v/acceptance
expectedbook={}
for g,p in sorted(E):expectedbook.setdefault(g,[]).append(p)
assert expectedbook==load(O/'source_book.json')
assert [dict(ciphertext=g,plaintext=p,weight=serialize(v)) for (g,p),v in sorted(E.items())]==load(O/'source_emissions.json')
assert [dict(plaintext=p,weight=serialize(v)) for p,v in sorted(A.items())]==load(O/'source_acceptance.json')
for p in set(p for g,p in E):assert sum(v for (g,x),v in E.items() if x==p)==1
assert len(set(p for g,p in E))==552
from tools.E216_channel_helpers import books
assert expectedbook==books()['v2']
tail=(1-min(A.values()))**10000;tailok=tail<=F(1,2)**1000
expected=dict(alphabet=23,component_rows=552,bigram_rows=529,emission_entries=len(E),min_acceptance=serialize(min(A.values())),max_acceptance=serialize(max(A.values())),IID_worst_fuse_unsafe_le_two_power_minus1000=tailok,tail_numerator_bits=tail.numerator.bit_length(),tail_denominator_bits=tail.denominator.bit_length(),not_finite_deck_likelihood=True)
assert expected==load(O/'source_summary.json')
# Exhaustive independent finite-cap IID attempts, then compare the production formula.
raw={'a':F(1,4),'b':F(1,2),'u':F(1,4)};safe={'a','b'};fuse=[]
for cap in (1,2,3):
    exact={k:F(0) for k in raw}
    for seq in product(raw,repeat=cap):
        w=F(1)
        for k in seq:w*=raw[k]
        selected=next((k for k in seq if k in safe),seq[-1]);exact[selected]+=w
    assert exact==finite_fuse(raw,safe,cap) and sum(exact.values())==1;fuse.append(dict(cap=cap,probabilities=serialize(exact),exhaustive_attempt_sequences=len(raw)**cap))
deck=dict(IID_AA=serialize(F(1,4)),without_replacement_AA=serialize(F(0)),different=True);dump(O/'finite_fuse_and_deck_control.json',dict(fuse=fuse,deck=deck))
gg=dict(fixtures=True,all23256literal_short_records=True,all11628disabled_old_records=True,all12long_numeric_fields=True,all552source_emission_rows_book_exact=True,finite_fuse_and_deck_distinction_exact=True,worst_IID_fuse_bound=tailok)
prior=prior_checks();dump(O/'summary_v2.json',dict(gates=gg,joint_surrogate_qualification=all(gg.values()),short_graph_records=records,literal_paths=literalpaths,old_disabled_records=oldmatches,long_numeric_records=12,source_emission_rows=552,source_emission_entries=len(E),IID_not_finite_deck=True,no_actual_cipher_or_native_recovery_claim=True))
dump(O/'validation_v2.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=77,production_emission_graph_or_source_deriver_imported=False,independent_literal_short_records=records,independent_long_numeric_records=12,independent_source_CSV_AST_catalog=True,independent_long_full_lex_extrema=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary_v2.json'))

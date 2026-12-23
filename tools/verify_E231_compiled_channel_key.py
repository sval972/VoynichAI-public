from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
O=Path('results/E231/v1');reg=load('data/metadata/E231_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_compiled_channel_key','tests.test_joint_channel_key','tests.test_sparse_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 63 tests' in q.stderr,(q.stdout,q.stderr)
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
def profile(name):
    reverse=name=='c_favored';start=dict(zip('abc',(F(1),)*3 if name=='uniform' else (F(1,2),F(1),F(2)) if reverse else (F(2),F(1),F(1,2))));pair={};tri={}
    for a in 'abc':
        for b in 'abc':
            i='abc'.index(a);j='abc'.index(b)
            if reverse:i,j=2-i,2-j
            pair[a,b]=F(1) if name=='uniform' else F(((i+1)*(j+2))%7+1,8)
            for c in 'abc':
                k='abc'.index(c)
                if reverse:k=2-k
                tri[a,b,c]=F(1) if name=='uniform' else F(((i+2)*(j+3)*(k+5))%19+1,25)
    return start,pair,tri
def clean(r):return {k:v for k,v in r.items() if k!='score_scope'}
def clean_eval(e):return {**e,'records':[clean(r) for r in e['records']]}
def literal_structure(tokens,order,rate):
    n=sum(len(t)+1 for t in tokens);nodes=[[] for _ in range(n+1)];off=0
    for ti,t in enumerate(tokens):
        end=off+len(t)
        for i in range(len(t)):
            for glyph,values in BOOK.items():
                if not t.startswith(glyph,i):continue
                dest=off+i+len(glyph)
                for plain in values:
                    f=((F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36))
                    if dest<end:f*=rate
                    if f:nodes[off+i].append((dest,plain,f))
        f=F(1) if ti==len(tokens)-1 else 1-rate
        if f:nodes[end].append((end+1,'',f))
        off=end+1
    reach=[set() for _ in nodes];reach[0].add('');features={};compiled=[{} for _ in nodes]
    for i in range(n):
        for history in sorted(reach[i]):
            local=[]
            for dest,plain,f in nodes[i]:
                h=history;terms=[]
                for letter in plain:
                    full=h+letter;terms.append(tuple('abc'.index(a) for a in full[-order:]));h=full[-(order-1):]
                last=(history+plain)[-(order-1):];reach[dest].add(last);feature=(history,plain);features[feature]=tuple(terms);local.append((dest,plain,tuple('abc'.index(a) for a in plain),f,last,feature))
            compiled[i][history]=local
    return dict(tokens=tokens,nodes=compiled,reach=reach,n=n),features
files=sorted(Path('results/E229/v1/units').glob('*.json'));assert len(files)==2070;features_checked=0;compilations=0
for index,file in enumerate(files):
    old=load(file);new=load(O/'units'/file.name);assert new['index']==old['index'];assert [clean_eval(e) for e in new['key_evaluations']]==[clean_eval(e) for e in old['key_evaluations']];assert new['searches']==old['searches']
    start,pair,tri=profile(old['profile']);g=CompiledChannelKey(BOOK,start,pair,F(*old['rate']),old['streams'],tri if old['order']==3 else None);expected=[];features={}
    for tokens in old['streams']:
        c,f=literal_structure(tokens,old['order'],F(*old['rate']));expected.append(c);features.update(f)
    assert g.compiled==expected and g.features==features and len(features)==new['compiled_features'];assert sum(sum(len(r) for r in c['reach']) for c in expected)==new['compiled_reachable_states'];compilations+=len(expected);features_checked+=len(features)
    if index%100==0:dump(O/'audit_progress.json',dict(stage='toy',instances=index+1,seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(stage='toy',gates_not_scored=True));sys.exit(2)
source=load(O/'source.json');assert len(source)==64;seen=set()
for z in source:
    key=(z['case_id'],z['arm']);assert key not in seen;seen.add(key);old=next(b for b in load(z['source_file']) if(b['case_id'],b['arm'])==key);assert clean(z['result'])==clean(old['result'])
book=defaultdict(set)
for file,isbigram in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(file).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and(not isbigram or z['v2_safe']):book[z['ciphertext']].add(z['plaintext'])
book={g:sorted(v) for g,v in book.items()};letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');weights={lang:{tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[lang]['3']} for lang in ('LA','EN')};swaps=load(O/'source_swaps.json');assert len(swaps)==16;families=defaultdict(list)
for z in swaps:
    old=next(b for b in load(z['source_file']) if(b['case_id'],b['arm'])==(z['case_id'],z['arm']));assert old['kind']=='natural' and old['arm']=='MATCHING_TRIGRAM';families[old['language'],old['rate']].append(z['pair'])
    key=list(range(23))
    if z['pair'] is not None:a,b=z['pair'];key[a],key[b]=key[b],key[a]
    assert z['key']==key;rename={a:letters[key[i]] for i,a in enumerate(letters)};mapped={glyph:[''.join(rename[a] for a in p) for p in values] for glyph,values in book.items()};w=weights[z['candidate_model']];start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};tri={p:v for p,v in w.items() if len(p)==3};graph=SparseTrigramChannelGraph(mapped,start,pair,F(0) if z['rate']=='0' else F(3,100),tri);r=graph.parse(old['result']['tokens']);assert clean(serialize(r))==clean(z['result'])
for fam,pairs in families.items():assert pairs==[None,[0,1],[11,12],[0,22]]
assert len(families)==4
gates=dict(all_old_joint_evaluation_fields=True,all_old_search_trajectories=True,literal_compilation_structure_exact=True,all_K23_identity_source_fields=True,registered_K23_mappings_exact=True,invalid_reset_inverse_lex_fixtures=True)
prior=prior_checks();dump(O/'summary.json',dict(gates=gates,joint_compiled_qualification=all(gates.values()),instances=2070,key_evaluations=12420,graph_records=14148,searches=24840,independent_compilation_streams=compilations,independent_feature_records=features_checked,source_identity=64,source_key_maps=16,no_new_keyrecovery_or_native_claim=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=63,all_E229_literal_qualified_fields_searches_exact=True,independent_literal_compilation_structure=True,production_constructor_inspected_not_scoring_or_search_called=True,K23_reference_uses_qualified_sparse_graph=True,all64identity16mapped_source_fields_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))

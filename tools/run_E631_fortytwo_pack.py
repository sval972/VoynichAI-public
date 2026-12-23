from pathlib import Path
import sys,time,io,unittest,copy,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E631_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E631/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==15
def paths(text,rules):
    n=len(text);edges={i:[(code,value) for code,value in rules if text.startswith(value,i)] for i in range(n)};counts=[0]*(n+1);counts[n]=1
    for i in range(n-1,-1,-1):counts[i]=sum(counts[i+len(value)] for code,value in edges[i])
    result=[]
    def visit(i,seq):
        if len(result)>=512:return
        if i==n:result.append(seq);return
        for code,value in edges[i]:visit(i+len(value),seq+[code])
    visit(0,[]);return counts[0],result
fixtures=0
for values in itertools.product(['a','b','aa'],repeat=2):
    rules=list(zip(['A','B'],values));table=dict(rules)
    for n in [1,2,3]:
        for chars in itertools.product('ab',repeat=n):
            text=''.join(chars);expected={row for k in range(1,n+1) for row in itertools.product(['A','B'],repeat=k) if ''.join(table[c] for c in row)==text};count,actual=paths(text,rules);assert count==len(expected) and set(map(tuple,actual))==expected;fixtures+=1
assert fixtures==126
selection=load('results/E630/v1/selection.json')['selected_words'];assert len(selection)==36;routes={(r['source'],r['word']):r for r in load('results/E630/v1/source_option_routes.json')};alphas=load('results/E590/v1/alphabets.json');boundaries=[];ready=True
for source,a in alphas.items():
    lines=Path(source).read_text(encoding='utf-8-sig').splitlines();rules=[tuple(line.split()) for line in lines[4:] if line.strip()];assert all(len(r)==2 and r[1] for r in rules) and len(rules)==len({r[0] for r in rules})==len(a['atom_alphabet'])
    for word in selection:
        total,literal=paths(word,rules);scoped=routes[source,word]['result'];equal=total<=512 and scoped['paths_complete'] and set(map(tuple,literal))==set(map(tuple,scoped['code_sequences']));ready &= equal and total>0
        boundaries.append(dict(source=source,raw_sha256=sha(source),word=word,total_literal_paths=total,literal_paths=literal,complete=total<=512,equals_scoped_paths=equal,original_rules=len(rules)))
dump(out/'literal_source_boundaries.json',boundaries)
if not ready:dump(out/'summary.json',dict(status='NOTREADY_SOURCE_BOUNDARY',records=len(boundaries),no_cipher_search=True));sys.exit(0)
oldmodels=load('results/E622/v1/NATIVE/models.json');teachers={t['model_id']:t for t in load('results/E610/v1/control_truth_AUDIT_ONLY.json')};lex=load('results/E590/v1/lexica.json');records=[];truth=[];ledger=[];members=[]
for m in oldmodels:
    oldmid=m['model_id'];mid=oldmid+'_42';s=copy.deepcopy(m['spec']);assert len(s['observed_option_groups'])==18
    if m['kind']=='NATIVE_ROUTE_UNION':
        direction=m['direction'];mapping=alphas[m['source']]['label_to_atom'];tail=[[''.join(mapping[c] for c in (path[::-1] if direction=='REVERSED_UNITS' else path)) for path in routes[m['source'],w]['result']['code_sequences']] for w in selection[12:]]
        for oldmember in m['old_model_ids']:members.append(dict(member_model_id=oldmember.removesuffix('_18')+'_42',old_member_model_id=oldmember,union_model_id=mid,recipe='Exact old18model plus this union common24tail',old_initial_routes_unchanged=True))
    else:
        teacher=teachers[m['old_model_ids'][0]];dictionary=lex[m['view']];index={ch:i for i,ch in enumerate(dictionary['unit_symbols'])};key=dict(teacher['actual_key'])
        def encode(w):return ''.join(key[index[ch]] for ch in w)
        extras=[w for w in sorted(dictionary['words']) if w not in teacher['words'] and len(w)<=32 and len(encode(w))<=64][:24];assert len(extras)==24;raws=[encode(w) for w in extras];tail=[[raw,next(a for a in s['atom_alphabet'] if a!=raw[0])+raw[1:]] for raw in raws];truth.append(dict(model_id=mid,source_teacher_model_id=teacher['model_id'],actual_key=teacher['actual_key'],words=teacher['words']+extras,true_raws=teacher['true_raws']+raws,new_words=extras))
    assert len(tail)==24;s['observed_option_groups']+=tail;assert len(s['observed_option_groups'])==42 and s['observed_option_groups'][:18]==m['spec']['observed_option_groups'];record={k:copy.deepcopy(v) for k,v in m.items() if k!='spec'};record.update(model_id=mid,original_union_model_id=oldmid,spec=s);records.append(record);used={a for g in s['observed_option_groups'] for raw in g for a in raw};F=len(set(s['atom_alphabet'])-used);ledger.append(dict(model_id=mid,kind=m['kind'],source=m['source'],direction=m['direction'],view=m['view'],groups=42,original_atoms=len(s['atom_alphabet']),original_domain=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1)),units=len(s['unit_inventory']),fresh_atoms=F,formal_E606_F_ge_M_scope=F>=len(s['unit_inventory']),unsupported_never_negative=True,prefix18_identical=True,positive_extension_not_assumed=True))
assert len(records)==32 and len(truth)==16 and len(members)==256;dump(out/'models.json',records);dump(out/'control_truth_AUDIT_ONLY.json',truth);dump(out/'scope_ledger.json',ledger);dump(out/'virtual_member_ledger.json',members);dump(out/'summary.json',dict(status='READY_PENDING_AUDIT',models=32,native=16,known=16,groups=42,virtual_native_members=256,source_boundary_records=72,fixtures=15,literal_parse_oracles=126,all_source_boundaries_equal=True,formal_scope_by_kind={kind:dict(collections.Counter(str(x['formal_E606_F_ge_M_scope']) for x in ledger if x['kind']==kind)) for kind in ['NATIVE_ROUTE_UNION','KNOWN_BLIND_BASE']},seconds=time.monotonic()-start,no_cipher_search=True));assert time.monotonic()-start<600

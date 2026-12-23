from pathlib import Path
import sys,time,itertools,collections,copy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for n in ['preregistration','output_freeze']:verify_bindings(load('data/metadata/E631_'+n+'.json')['bindings'])
check_guard('E631_FORTYTWO_GROUP_INPUT_PACK');out=Path('results/E631/v1');summary=load(out/'summary.json');selection=load('results/E630/v1/selection.json')['selected_words'];boundaries=load(out/'literal_source_boundaries.json');alphas=load('results/E590/v1/alphabets.json');scoped={(r['source'],r['word']):r['result'] for r in load('results/E630/v1/source_option_routes.json')}
def forward(text,rules):
    dp=[set() for _ in range(len(text)+1)];dp[0].add(())
    for i in range(len(text)):
        for code,value in rules:
            if text.startswith(value,i):
                for prefix in dp[i]:dp[i+len(value)].add(prefix+(code,))
    return dp[-1]
fixtures=0
for vals in itertools.product(['a','b','aa'],repeat=2):
    rules=list(zip(['A','B'],vals));table=dict(rules)
    for n in [1,2,3]:
        for chars in itertools.product('ab',repeat=n):
            text=''.join(chars);expected={row for k in range(1,n+1) for row in itertools.product(['A','B'],repeat=k) if ''.join(table[c] for c in row)==text};assert forward(text,rules)==expected;fixtures+=1
assert fixtures==126 and len(boundaries)==72;full={};mismatches=[]
for source,a in alphas.items():
    rules=[tuple(line.split()) for line in Path(source).read_text(encoding='utf-8-sig').splitlines()[4:] if line.strip()];assert len(rules)==len(a['atom_alphabet']) and a['label_to_atom']==dict(zip(sorted(code for code,value in rules),a['atom_alphabet']))
    for word in selection:
        actual=forward(word,rules);row=next(b for b in boundaries if b['source']==source and b['word']==word);assert row['raw_sha256']==sha(source) and row['original_rules']==len(rules) and row['total_literal_paths']==len(actual);equal=len(actual)<=512 and scoped[source,word]['paths_complete'] and actual==set(map(tuple,scoped[source,word]['code_sequences']));assert row['equals_scoped_paths']==equal and row['complete']==(len(actual)<=512)
        assert set(map(tuple,row['literal_paths']))<=actual
        if row['complete']:assert set(map(tuple,row['literal_paths']))==actual
        if not equal or not actual:mismatches.append(dict(source=source,word=word))
        full[source,word]=actual
if summary['status']=='NOTREADY_SOURCE_BOUNDARY':
    assert mismatches;dump(out/'independent_fortytwo_pack_audit.json',dict(status='pass_preserved_source_boundary_refusal',P1=True,P2=True,P3=True,P4=True,P5=True,pack_ready=False,mismatches=mismatches,no_cipher_search=True));sys.exit(0)
assert summary['status']=='READY_PENDING_AUDIT' and not mismatches
old={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json')};models=load(out/'models.json');ledger={r['model_id']:r for r in load(out/'scope_ledger.json')};truth={r['model_id']:r for r in load(out/'control_truth_AUDIT_ONLY.json')};teachers={t['model_id']:t for t in load('results/E610/v1/control_truth_AUDIT_ONLY.json')};lex=load('results/E590/v1/lexica.json');oldmembers={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};virtual=load(out/'virtual_member_ledger.json');expectedvirtual=[]
for m in models:
    previous=old[m['original_union_model_id']];s=m['spec'];mid=m['model_id'];assert mid==previous['model_id']+'_42' and m['old_model_ids']==previous['old_model_ids']
    for field in ['kind','source','view','direction']:assert m[field]==previous[field]
    assert {k:v for k,v in s.items() if k!='observed_option_groups'}=={k:v for k,v in previous['spec'].items() if k!='observed_option_groups'} and s['observed_option_groups'][:18]==previous['spec']['observed_option_groups'] and len(s['observed_option_groups'])==42
    tail=s['observed_option_groups'][18:]
    if m['kind']=='NATIVE_ROUTE_UNION':
        inv={v:k for k,v in alphas[m['source']]['label_to_atom'].items()}
        for word,g in zip(selection[12:],tail):
            recovered=[tuple(inv[a] for a in raw) for raw in g]
            if m['direction']=='REVERSED_UNITS':recovered=[x[::-1] for x in recovered]
            assert len(recovered)==len(set(recovered)) and set(recovered)==full[m['source'],word]
        for oldmid in m['old_model_ids']:
            oldspec=oldmembers[oldmid];assert oldspec['observed_option_groups'][6:]==previous['spec']['observed_option_groups'][6:];assert all(oldspec[k]==s[k] for k in s if k!='observed_option_groups');expectedvirtual.append(dict(member_model_id=oldmid.removesuffix('_18')+'_42',old_member_model_id=oldmid,union_model_id=mid,recipe='Exact old18model plus this union common24tail',old_initial_routes_unchanged=True))
    else:
        t=truth[mid];teacher=teachers[previous['old_model_ids'][0]];dictionary=lex[m['view']];indices={c:i for i,c in enumerate(dictionary['unit_symbols'])};key=dict(t['actual_key']);assert t['actual_key']==teacher['actual_key'] and t['source_teacher_model_id']==teacher['model_id'];encode=lambda w:''.join(key[indices[c]] for c in w);extras=[w for w in sorted(dictionary['words']) if w not in teacher['words'] and len(w)<=32 and len(encode(w))<=64][:24];raws=[encode(w) for w in extras];assert t['new_words']==extras and t['words']==teacher['words']+extras and t['true_raws']==teacher['true_raws']+raws
        assert tail==[[raw,next(a for a in s['atom_alphabet'] if a!=raw[0])+raw[1:]] for raw in raws]
        assert set(key)==set(s['unit_inventory']) and len(key)==len(set(key.values())) and all(1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for v in key.values())
        assert all(raw in group and encode(word)==raw for word,raw,group in zip(t['words'],t['true_raws'],s['observed_option_groups']))
    used={a for g in s['observed_option_groups'] for raw in g for a in raw};r=ledger[mid];F=len(set(s['atom_alphabet'])-used);assert r['fresh_atoms']==F and r['formal_E606_F_ge_M_scope']==(F>=len(s['unit_inventory'])) and r['original_domain']==sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1)) and r['prefix18_identical'] and r['positive_extension_not_assumed']
assert len(models)==len(ledger)==32 and len(truth)==16 and virtual==expectedvirtual and len(virtual)==256 and len({x['member_model_id'] for x in virtual})==256;assert 'Ran 15 tests' in (out/'fixtures.txt').read_text(encoding='utf8') and time.monotonic()-start<600
dump(out/'independent_fortytwo_pack_audit.json',dict(status='pass_exact_fortytwo_pack_full_source_routes_and_control_teachers',P1=True,P2=True,P3=True,P4=True,P5=True,pack_ready=True,models=32,native=16,controls=16,virtual_native_members=256,source_boundary_records=72,all_full_source_paths_equal_scoped=True,all18prefixes_and_other_fields_literal=True,fixtures=15,literal_parse_oracles=126,formal_scope_by_kind={kind:dict(collections.Counter(str(r['formal_E606_F_ge_M_scope']) for r in ledger.values() if r['kind']==kind)) for kind in ['NATIVE_ROUTE_UNION','KNOWN_BLIND_BASE']},no_producer_or_route_adapter_import=True,no_cipher_search=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FORTYTWO_PACK',models=32,source_boundaries=72))

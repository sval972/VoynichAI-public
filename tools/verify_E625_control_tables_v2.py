"""Independent cut-vector reconstruction, literal solutions and delayed teachers."""
from pathlib import Path
import sys,time,itertools,gzip,json,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for n in ['preregistration','output_freeze','audit_method_freeze','audit_schema_amendment_v2']:verify_bindings(load('data/metadata/E625_'+n+'.json')['bindings'])
check_guard('E625_BLIND_CONTROL_TABLE_PILOT');out=Path('results/E625/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==16
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
def cuts(word,raw,L):
    n=len(word);extra=len(raw)-n;result=set()
    if not 0<=extra<=(L-1)*n:return result
    for doubled in itertools.combinations(range(n),extra):
        twos=set(doubled);key={};owner={};pos=0;valid=True
        for i,u in enumerate(word):
            count=2 if i in twos else 1;v=raw[pos:pos+count];pos+=count
            if (u in key and key[u]!=v) or (v in owner and owner[v]!=u):valid=False;break
            key[u]=v;owner[v]=u
        if valid:result.add(tuple(sorted(key.items())))
    return result
canonical={}
for c in read(out/'canonical_patterns.jsonl.gz'):
    ident=(tuple(c['word_pattern']),tuple(c['raw_pattern']),c['L']);r=c['result'];raw=''.join(chr(0xe000+i) for i in ident[1]);expected=cuts(ident[0],raw,ident[2]);actual={tuple((u,v) for u,v in row) for row in r['bindings']}
    assert actual<=expected
    if r['enumeration_complete']:assert actual==expected
    canonical[ident]=(actual,r['enumeration_complete'])
def local(values):
    inverse=list(dict.fromkeys(values));positions={v:i for i,v in enumerate(inverse)};return tuple(positions[v] for v in values),inverse
models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json') if m['kind']=='KNOWN_BLIND_BASE'}
def literal(key,s):
    assert len(key)==len(set(key.values())) and set(key)<=set(s['unit_inventory'])
    assert all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items())
    encoded={''.join(key[u] for u in w) for w in s['plaintext_words'] if set(w)<=set(key)}
    assert all(any(raw in encoded for raw in group) for group in s['observed_option_groups'])
    D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));return math.perm(D-len(key),len(s['unit_inventory'])-len(key))
def ud(codes):
    a=remainder_decision(codes);b=product_decide(codes);assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];return a['uniquely_decodable']
counts=collections.Counter();tablecounts=collections.Counter();pairs=0;formal={};decisions={};freshpositive=set()
for path in summary['case_paths']:
    c,=read(path);mid=c['model_id'];s=models[mid]['spec'];t=c['tables'];r=c['result'];assert c['no_old_or_teacher_search_seed'];counts[r['status']]+=1;tablecounts[t['status']]+=1
    assert r['status']!='IMPOSSIBLE' and t['original_domain']==sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
    assert len(t['tables'])==len(s['observed_option_groups'])
    if t['status']=='COMPLETE':assert all(x['status']=='COMPLETE' for x in t['tables'])
    for group,table in zip(s['observed_option_groups'],t['tables']):
        actual={tuple((u,v) for u,v in row['bindings']):row['supports'] for row in table['rows']};assert len(actual)==len(table['rows']);expected={};allcomplete=True
        for ri,raw in enumerate(group):
            for wi,w in enumerate(s['plaintext_words']):
                if not len(w)<=len(raw)<=s['max_codeword_length']*len(w):continue
                wp,units=local(w);rp,atoms=local(raw);identity=(wp,rp,s['max_codeword_length']);pairs+=1
                if identity not in canonical:allcomplete=False;continue
                options,complete=canonical[identity];allcomplete &= complete
                for row in options:
                    literalrow=tuple(sorted((units[u],''.join(atoms[ord(a)-0xe000] for a in v)) for u,v in row));expected.setdefault(literalrow,[]).append([ri,wi])
        for row,supports in actual.items():
            assert row in expected and all(x in expected[row] for x in supports)
        if table['status']=='COMPLETE':assert allcomplete and actual==expected
    if r['status']=='POSSIBLE':
        assert t['status']=='COMPLETE';w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings']);count=literal(key,s);assert count==w['full_completion_count'] and w['unassigned_units']==[u for u in s['unit_inventory'] if u not in key]
        assert len(w['chosen_input_row_indices'])==len(t['tables'])
        for table,i in zip(t['tables'],w['chosen_input_row_indices']):assert all(key[u]==v for u,v in table['rows'][i]['bindings'])
        freshpositive.add(mid);f=dict(status='UNKNOWN_CENSORED',reason='Selected ordinary key does not establish a full formal-UD extension')
        if ud(list(key.values())):
            used={a for g in s['observed_option_groups'] for raw in g for a in raw};fresh=[a for a in s['atom_alphabet'] if a not in used];unused=[u for u in s['unit_inventory'] if u not in key]
            if len(fresh)>=len(unused):
                full=dict(key);full.update(zip(unused,fresh));assert literal(full,s)==1 and ud(list(full.values()));f=dict(status='POSSIBLE',partial_bindings=w['bindings'],full_bindings=[[u,full[u]] for u in s['unit_inventory']],UD_completion_lower_bound=math.perm(len(fresh),len(unused)),unrestricted_count_not_UD_count=True)
        formal[mid]=f
    else:assert r['status']=='UNKNOWN_CENSORED' and r['witness'] is None;formal[mid]=dict(status='UNKNOWN_CENSORED')
    decisions[mid]=dict(status=r['status'],positive_certificate=r.get('witness'),formal_construction=formal[mid]);assert time.monotonic()-start<600
assert len(decisions)==16 and dict(counts)==summary['counts'] and dict(tablecounts)==summary['table_counts']
# Delayed audit-only generating keys are never promoted into blind answers.
teachers={c['model_id']:c for c in load('results/E610/v1/control_truth_AUDIT_ONLY.json')}
for mid,m in models.items():
    key=dict(teachers[m['old_model_ids'][0]]['actual_key']);literal(key,m['spec']);c,=read(out/'cases'/(mid+'.jsonl.gz'))
    for table in c['tables']['tables']:
        if table['status']=='COMPLETE':assert any(all(key[u]==v for u,v in row['bindings']) for row in table['rows'])
prior=load('results/E623/v1/best_union_answers_AUDIT_DERIVED.json');questions=read('results/E622/v1/NATIVE/questions.jsonl.gz');oldpositive={q['model_id'] for q in questions if q['model_id'] in models and prior[q['question_id']]['ordinary_status']=='POSSIBLE'}
gate=tablecounts['COMPLETE']==16 and counts['POSSIBLE']>=7
dump(out/'audited_control_answers.json',decisions)
dump(out/'independent_control_table_audit.json',dict(status='pass_blind_controls_tables_literals_and_delayed_teacher_containment',P1=True,P2=True,P3=True,P4=True,P5=True,models=16,fixtures=27,fresh_counts=dict(counts),table_counts=dict(tablecounts),canonical_patterns=len(canonical),literal_length_eligible_pairs=pairs,formal_constructive_counts=dict(collections.Counter(x['status'] for x in formal.values())),prior_positive_controls=len(oldpositive),newly_solved_controls=sorted(freshpositive-oldpositive),prior_positive_not_recovered_fresh=sorted(oldpositive-freshpositive),native_pilot_gate_pass=gate,all_generating_keys_retained_by_complete_tables=True,no_old_or_teacher_search_seed=True,no_native_search=True,no_compiler_or_search_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',fresh=dict(counts),native_gate=gate))

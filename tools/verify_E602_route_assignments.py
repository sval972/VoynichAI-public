"""Independent rendered identity, route coverage and literal member audit."""
from pathlib import Path
import sys,gzip,json,math,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E602_preregistration.json','data/metadata/E602_input_freeze.json','data/metadata/E602_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E602_ROUTE_WIDE_ASSIGNMENT_DECISIONS');out=Path('results/E602/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
old=read('results/E601/v1/cases.jsonl.gz');old_by_id={c['target_id']:c for c in old};prior={r['target_id']:r for r in read('results/E601/v1/all_target_projections_AUDIT_DERIVED.jsonl.gz')};alphabets=load('results/E590/v1/alphabets.json');lexica=load('results/E590/v1/lexica.json');renderers={}
for source,a in alphabets.items():
    table=dict(line.split() for line in Path(source).read_text(encoding='utf-8-sig').splitlines()[4:] if line.strip());renderers[source]={a['label_to_atom'][label]:table[label] for label in a['formal_labels']}
def surface(raw,renderer,direction):return ''.join(renderer[c] for c in (raw[::-1] if direction=='REVERSED_UNITS' else raw))
proposals=[];seen={}
for c in old:
    if c['kind'] not in ['NATIVE_PRIOR_WORD_CHOICES','NATIVE_RENDERED_UD_WORD_CHOICES']:continue
    d=c['source_cell']['source_cell']['direction'];renderer=renderers[c['identity']['source']];mapping={}
    for w,raw in c['positive_queries']:
        physical=surface(raw,renderer,d);assert physical not in mapping or mapping[physical]==w;mapping[physical]=w
    mapping={s:mapping[s] for s in sorted(mapping)};assert set(mapping)==set(['okaiin','otol','otaiin','okol','okaly','otaldy']);identity=dict(view=c['identity']['view'],direction=d,word_assignment=mapping);key=json.dumps(identity,sort_keys=True,separators=(',',':'))
    if key not in seen:
        pid='P'+str(len(proposals)).zfill(2);seen[key]=pid;symbols=lexica[c['identity']['view']]['unit_symbols'];proposals.append(dict(proposal_id=pid,identity=identity,literal_proposed_words={s:''.join(symbols[u] for u in w) for s,w in mapping.items()},origins=[]))
    next(q for q in proposals if q['proposal_id']==seen[key])['origins'].append(dict(old_target_id=c['target_id'],model_id=c['model_id'],kind=c['kind'],old_status=prior[c['target_id']]['status']))
assert proposals==load(out/'proposals.json');expected=[]
def query_set(qs):return sorted(json.dumps(q,separators=(',',':')) for q in qs)
def add(c,kind,qs,pid=None,comparisons=None):
    comp=comparisons or [];expected.append(dict(target_id='U'+str(len(expected)).zfill(4),kind=kind,proposal_id=pid,model_id=c['model_id'],identity=c['identity'],source_cell=c['source_cell'],original_spec=c['original_spec'],positive_queries=qs,auxiliary_alphabet=c['auxiliary_alphabet'],original_domain=c['original_domain'],auxiliary_domain=c['auxiliary_domain'],must_not_be_impossible=kind=='KNOWN_SUPPLIED_WORDS' or any(r['old_status']=='POSSIBLE' for r in comp),source_routes_complete=c['source_routes_complete'],origin_E601_target=c['target_id'],prior_comparisons=comp))
for c in old:
    if c['kind']=='KNOWN_SUPPLIED_WORDS':add(c,'KNOWN_SUPPLIED_WORDS',c['positive_queries'],comparisons=[dict(old_target_id=c['target_id'],old_status=prior[c['target_id']]['status'])])
base=[c for c in old if c['kind']=='NATIVE_BASE']
for proposal in proposals:
    ident=proposal['identity'];targets=[c for c in base if c['identity']['view']==ident['view'] and c['source_cell']['source_cell']['direction']==ident['direction']];assert len(targets)==32;assert len({c['identity']['source'] for c in targets})==2 and all(sorted(c['source_cell']['source_cell']['route_index'] for c in targets if c['identity']['source']==source)==list(range(16)) for source in {c['identity']['source'] for c in targets})
    for c in targets:
        renderer=renderers[c['identity']['source']];qs=[]
        for raw in c['identity']['observed_occurrences']:qs.append([ident['word_assignment'][surface(raw,renderer,ident['direction'])],raw])
        comp=[]
        for origin in proposal['origins']:
            oc=old_by_id[origin['old_target_id']]
            if oc['model_id']==c['model_id'] and oc['original_spec']==c['original_spec'] and query_set(oc['positive_queries'])==query_set(qs):comp.append(dict(old_target_id=oc['target_id'],old_status=prior[oc['target_id']]['status']))
        add(c,'ROUTE_WIDE_NATIVE_ASSIGNMENT',qs,proposal['proposal_id'],comp)
cases=read(out/'cases.jsonl.gz');assert len(cases)==len(expected)==16+32*len(proposals);by_id={};classes={};payloads={}
def signature(s,qs):
    ids={};rows=[]
    for group in s['observed_option_groups']:
        for raw in group:
            row=[]
            for atom in raw:
                if atom not in ids:ids[atom]=len(ids)
                row.append(ids[atom])
            rows.append(row)
    flat=dict(plaintext_words=s['plaintext_words'],unit_inventory=s['unit_inventory'],max_codeword_length=s['max_codeword_length'],raw_pattern=rows,both_original_and_auxiliary_capacity_must_be_sufficient=True);payload=dict(flat_positive_pattern_payload=flat,option_group_sizes=[len(g) for g in s['observed_option_groups']],query_units_and_patterns=[[w,[ids[c] for c in raw]] for w,raw in qs],positive_disjunction_capacity_only=True);return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest(),payload,ids
def domain(s):return sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
for c,e in zip(cases,expected):
    for field,value in e.items():assert c[field]==value,(c['target_id'],field)
    sig,payload,ids=signature(c['original_spec'],c['positive_queries']);assert c['canonical_signature']==sig and c['observed_atom_ids']==ids and domain(c['original_spec'])==c['original_domain']>=len(c['original_spec']['unit_inventory']);assert domain(dict(c['original_spec'],atom_alphabet=c['auxiliary_alphabet']))==c['auxiliary_domain']>=len(c['original_spec']['unit_inventory']);by_id[c['target_id']]=c;payloads[c['target_id']]=payload;classes.setdefault(sig,dict(representative_target_id=c['target_id'],members=[]))['members'].append(c['target_id'])
assert classes==load(out/'computation_classes.json')['classes']
def make_witness(s,key):
    words=sorted(set(map(tuple,s['plaintext_words'])));enc={}
    for i,w in enumerate(words):
        if set(w)<=set(key):enc.setdefault(''.join(key[u] for u in w),[]).append(i)
    return dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in s['unit_inventory'] if u not in key],full_completion_count=math.perm(domain(s)-len(key),len(s['unit_inventory'])-len(key)),certain_option_lexical_witness_indices=[[[option,i] for option,raw in enumerate(sorted(set(g),key=lambda raw:(len(raw),raw))) for i in enc.get(raw,[])] for g in s['observed_option_groups']])
def literal(w,s,qs):
    key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(s['unit_inventory']);assert all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items());expected=make_witness(s,key)
    for field,value in expected.items():assert w[field]==value
    assert all(expected['certain_option_lexical_witness_indices']) and expected['full_completion_count']>0
    for word,raw in qs:assert tuple(word) in set(map(tuple,s['plaintext_words'])) and raw in {r for g in s['observed_option_groups'] for r in g} and set(word)<=set(key) and ''.join(key[u] for u in word)==raw
    return key
summary=load(out/'summary.json');counts=collections.Counter();decisions={};old_comparisons=0
for n,path in enumerate(summary['decision_paths']):
    r=load(path);sig=list(classes)[n];g=classes[sig];c=by_id[g['representative_target_id']];s=c['original_spec'];aux=dict(s,atom_alphabet=c['auxiliary_alphabet']);a=r['auxiliary_result'];status=a['status'];assert r['class_index']==n and r['canonical_signature']==sig and r['representative_target_id']==c['target_id'] and r['kind']==c['kind'] and r['proposal_id']==c['proposal_id'] and r['model_id']==c['model_id'] and r['prior_keys_and_statuses_not_parsed_for_search'];assert r['original_domain']==domain(s) and r['auxiliary_domain']==domain(aux)==a['codeword_domain_size'] and 0<a['time_limit_seconds']<=15;counts[status]+=1;decisions[sig]=r
    for tid in g['members']:
        member=by_id[tid]
        if member['must_not_be_impossible']:assert status!='IMPOSSIBLE'
        for old_result in member['prior_comparisons']:
            if status in ['POSSIBLE','IMPOSSIBLE'] and old_result['old_status'] in ['POSSIBLE','IMPOSSIBLE']:assert status==old_result['old_status'];old_comparisons+=1
    if status=='POSSIBLE':
        key=literal(a['witness'],aux,c['positive_queries']);assert all(set(v)<=set(c['observed_atom_ids']) for v in key.values());assert literal(r['original_certificate'],s,c['positive_queries'])==key and r['original_certificate']['transported_queries']==c['positive_queries'] and r['original_certificate']['source_completion_count']==a['witness']['full_completion_count']
    elif status=='IMPOSSIBLE':assert a['witness'] is None and r['original_certificate'] is None and a['negative_certificate'] and a['stop_reason'] is None and c['source_routes_complete']
    else:assert status=='UNKNOWN_CENSORED' and a['witness'] is None and r['original_certificate'] is None and a['stop_reason'] in ['NODE_CAP','STATE_CAP','TIME_CAP']
assert summary['halt'] is None and dict(counts)==summary['counts'] and len(decisions)==summary['processed_classes'];projections=[];by_proposal={};kind_counts={}
for c in cases:
    rec=decisions.get(c['canonical_signature']);fresh=rec['auxiliary_result']['status'] if rec else 'NOT_RUN_E602';prior_complete={r['old_status'] for r in c['prior_comparisons'] if r['old_status'] in ['POSSIBLE','IMPOSSIBLE']};assert len(prior_complete)<=1;best=fresh if fresh in ['POSSIBLE','IMPOSSIBLE'] else next(iter(prior_complete)) if prior_complete else fresh;row=dict(target_id=c['target_id'],proposal_id=c['proposal_id'],model_id=c['model_id'],kind=c['kind'],source_cell=c['source_cell'],fresh_status=fresh,best_known_status=best,prior_comparisons=c['prior_comparisons'],representative_target_id=rec['representative_target_id'] if rec else None,positive_certificate=None,no_fresh_target_solver_run=True)
    if fresh=='POSSIBLE':
        rep=by_id[rec['representative_target_id']];assert payloads[c['target_id']]==payloads[rep['target_id']];reverse={i:atom for atom,i in c['observed_atom_ids'].items()};rename={atom:reverse[i] for atom,i in rep['observed_atom_ids'].items()};key={u:''.join(rename[a] for a in v) for u,v in rec['original_certificate']['bindings']};cert=make_witness(c['original_spec'],key);literal(cert,c['original_spec'],c['positive_queries']);row['positive_certificate']=cert
    elif best=='POSSIBLE':
        origin=next(r['old_target_id'] for r in c['prior_comparisons'] if r['old_status']=='POSSIBLE');cert=prior[origin]['positive_certificate'];literal(cert,c['original_spec'],c['positive_queries']);row['positive_certificate']=cert;row['positive_certificate_origin']='E601:'+origin
    if best=='IMPOSSIBLE':assert c['source_routes_complete'] and not c['must_not_be_impossible']
    projections.append(row);kind_counts.setdefault(c['kind'],collections.Counter())[fresh]+=1
    if c['proposal_id'] is not None:by_proposal.setdefault(c['proposal_id'],[]).append(row)
profiles=[]
for proposal in proposals:
    rows=by_proposal[proposal['proposal_id']];assert len(rows)==32;fresh=collections.Counter(r['fresh_status'] for r in rows);best=collections.Counter(r['best_known_status'] for r in rows)
    def classify(counts):return 'POSSIBLE_SOMEWHERE' if counts['POSSIBLE'] else 'EXCLUDED_ALL_AVAILABLE_ROUTES' if counts['IMPOSSIBLE']==32 else 'UNRESOLVED'
    profiles.append(dict(proposal_id=proposal['proposal_id'],view=proposal['identity']['view'],direction=proposal['identity']['direction'],origins=proposal['origins'],fresh_counts=dict(fresh),best_known_counts=dict(best),fresh_conclusion=classify(fresh),best_known_conclusion=classify(best),no_language_or_independent_solver_confirmation=True))
savegz(out/'all_target_projections_AUDIT_DERIVED.jsonl.gz',projections);dump(out/'proposal_route_profiles_AUDIT_DERIVED.json',profiles);assert 'Ran 7 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_route_wide_assignment_audit.json',dict(status='pass_independent_route_wide_assignment_audit',P1=True,P2=True,P3=True,P4=True,P5=True,unique_proposals=len(proposals),targets=len(cases),registered_classes=len(classes),processed_classes=len(decisions),class_counts=dict(counts),fresh_target_counts_by_kind={k:dict(v) for k,v in kind_counts.items()},best_known_proposal_conclusions=dict(collections.Counter(p['best_known_conclusion'] for p in profiles)),completed_prior_target_comparisons=old_comparisons,all_classes_processed=len(decisions)==len(classes),no_surface_capacity_or_search_module_import=True,no_language_or_translation_claim=True));print(dict(status='AUDITED',classes=len(decisions),counts=dict(counts),profiles=profiles))

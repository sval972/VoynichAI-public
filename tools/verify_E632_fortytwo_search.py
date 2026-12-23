from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,canonical_audit,table_audit,certificate,formal_extension,fits
from tools.E632_independent_factor_oracle import FactorOracle
start=time.monotonic()
for n in ['preregistration','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E632_'+n+'.json')['bindings'])
check_guard('E632_FRESH_FORTYTWO_SEARCH');out=Path('results/E632/v1');p=load('data/metadata/E632_preregistration.json');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==32;models={m['model_id']:m for m in load('results/E631/v1/models.json')};canonical=canonical_audit(out/'canonical_patterns.jsonl.gz');oracle=FactorOracle(out/'independent_negative_LIA',p);cases={};proofs={};fresh=collections.Counter();bykind={};tables=collections.Counter();oracles=collections.Counter();pairs=0;pairednegative=set();unconfirmed=set()
def add(entries,w,s,ref):
    key=dict(w['bindings']);assert len(key)==len(w['bindings']);cert=certificate(key,s)
    if 'full_completion_count' in w:assert w['full_completion_count']==cert['full_completion_count']
    existing=next((e for e in entries if e['ordinary_certificate']['bindings']==cert['bindings']),None)
    if existing:existing['source_refs'].append(ref)
    else:entries.append(dict(ordinary_certificate=cert,formal_certificate=formal_extension(key,s),source_refs=[ref]))
for path in summary['case_paths']:
    c,=read(path);mid=c['model_id'];m=models[mid];s=m['spec'];t=c['tables'];r=c['result'];assert c['kind']==m['kind'] and c['no_old_supplied_word_or_teacher_seed'];pairs+=table_audit(t,s,canonical);fresh[r['status']]+=1;bykind.setdefault(m['kind'],collections.Counter())[r['status']]+=1;tables[t['status']]+=1;entries=[]
    if r['status']=='POSSIBLE':
        assert t['status']=='COMPLETE';w=r['witness'];add(entries,w,s,dict(kind='FRESH_BLIND_SEARCH',path=path));key=dict(w['bindings']);assert len(w['chosen_input_row_indices'])==42
        for g,i in zip(t['tables'],w['chosen_input_row_indices']):assert all(key[u]==v for u,v in g['rows'][i]['bindings'])
    elif r['status']=='IMPOSSIBLE':assert m['kind']!='KNOWN_BLIND_BASE' and t['status']=='COMPLETE' and r['witness'] is None
    else:assert r['status']=='UNKNOWN_CENSORED' and r['witness'] is None
    if r['status']=='IMPOSSIBLE':
        groups=[[row['bindings'] for row in g['rows']] for g in t['tables']] if t['tables'] is not None else [];o=oracle.check(groups,s,mid);dump(oracle.out/(mid+'.json'),o);oracles[o['status']]+=1
        assert o['status']!='POSSIBLE','Completed negative/independent positive disagreement'
        if o['status']=='IMPOSSIBLE':pairednegative.add(mid)
        else:unconfirmed.add(mid)
    cases[mid]=c;proofs[mid]=entries;print(dict(model=mid,table=t['status'],fresh=r['status']),flush=True);assert time.monotonic()-start<p['audit_seconds']
assert len(cases)==32 and dict(fresh)==summary['counts'] and dict(tables)==summary['table_counts']
# Delayed old-key and teacher inspection. No old key is assumed to extend.
oldnative=load('results/E629/v1/positive_proofs_AUDIT_DERIVED.json');oldcontrol=load('results/E628/v1/audited_control_answers.json');selected=load('results/E630/v1/selection.json')['selected_words'];diagnostics=[];literal_extensions=0;conditional_closed=0
def compatible(row,key,owner):
    return all((u not in key or key[u]==v) and (v not in owner or owner[v]==u) for u,v in row)
for mid,m in models.items():
    oldmid=m['original_union_model_id'];s=m['spec'];oldspec=dict(s,observed_option_groups=s['observed_option_groups'][:18]);c=cases[mid];t=c['tables'];entries=proofs[mid]
    if m['kind']=='NATIVE_ROUTE_UNION':sources=[dict(witness=e['ordinary_certificate'],source_kind='E629_BLIND_NATIVE',source_id=e['proof_id']) for e in oldnative[oldmid]]
    else:
        old=oldcontrol[oldmid];sources=[dict(witness=old['fresh_certificate'],source_kind='E628_BLIND_CONTROL',source_id=oldmid)] if old['fresh_certificate'] else []
    for source in sources:
        w=source['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings']);certificate(key,oldspec);owner={v:u for u,v in key.items()};literal=fits(key,s);missing=[i for i,g in enumerate(s['observed_option_groups']) if not fits(key,dict(s,observed_option_groups=[g]))];counts=[];empty=[]
        if t['tables'] is not None:
            for i,g in enumerate(t['tables']):
                count=sum(compatible(row['bindings'],key,owner) for row in g['rows']);counts.append(count if g['status']=='COMPLETE' else None)
                if g['status']=='COMPLETE' and count==0:empty.append(i)
        assert all(i>=18 for i in empty)
        if literal:
            assert not empty and c['result']['status']!='IMPOSSIBLE' and mid not in pairednegative;add(entries,w,s,dict(kind='LITERAL_PRIOR_BLIND_EXTENSION',source_kind=source['source_kind'],source_id=source['source_id']));literal_extensions+=1;status='LITERAL_POSITIVE_EXTENSION'
        elif empty:conditional_closed+=1;status='THIS_FIXED_KEY_CYLINDER_IMPOSSIBLE'
        else:status='NEEDS_SEARCH'
        diagnostics.append(dict(model_id=mid,kind=m['kind'],source_kind=source['source_kind'],source_id=source['source_id'],base_bindings=w['bindings'],status=status,literal_missing_group_indices=missing,complete_factor_compatible_row_counts=counts,empty_complete_group_indices=empty,native_empty_type_labels=[selected[i-6] for i in empty] if m['kind']=='NATIVE_ROUTE_UNION' else None,not_global_family_negative=True,unassigned_units_remain_free=True))
teachers={t['model_id']:t for t in load('results/E631/v1/control_truth_AUDIT_ONLY.json')}
for mid,t in teachers.items():
    s=models[mid]['spec'];key=dict(t['actual_key']);certificate(key,s);c=cases[mid];assert c['result']['status']!='IMPOSSIBLE'
    for g in c['tables']['tables'] or []:
        if g['status']=='COMPLETE':assert any(all(key[u]==v for u,v in row['bindings']) for row in g['rows'])
best={};bestbykind={};oldmembers={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};members={}
for mid,m in models.items():
    entries=proofs[mid];s=m['spec']
    if mid in pairednegative:assert not entries;ordinary=formal='IMPOSSIBLE'
    else:ordinary='POSSIBLE' if entries else 'UNKNOWN_CENSORED';formal='POSSIBLE' if any(e['formal_certificate'] for e in entries) else 'UNKNOWN_CENSORED'
    for i,e in enumerate(entries):e['proof_id']=mid+'_P'+str(i).zfill(3)
    best[mid]=dict(kind=m['kind'],fresh_status=cases[mid]['result']['status'],ordinary_status=ordinary,formal_UD_status=formal,proof_ids=[e['proof_id'] for e in entries],unconfirmed_negative=mid in unconfirmed);k=bestbykind.setdefault(m['kind'],dict(ORDINARY=collections.Counter(),FORMAL_UD=collections.Counter()));k['ORDINARY'][ordinary]+=1;k['FORMAL_UD'][formal]+=1
    if m['kind']=='NATIVE_ROUTE_UNION':
        for oldmid in m['old_model_ids']:
            oldspec=oldmembers[oldmid];member=dict(oldspec,observed_option_groups=oldspec['observed_option_groups']+s['observed_option_groups'][18:]);assert len(member['observed_option_groups'])==42;supported=[e for e in entries if fits(dict(e['ordinary_certificate']['bindings']),member)];memberid=oldmid.removesuffix('_18')+'_42';members[memberid]=dict(union_model_id=mid,old_member_model_id=oldmid,ordinary_status='IMPOSSIBLE' if mid in pairednegative else 'POSSIBLE' if supported else 'UNKNOWN_CENSORED',formal_UD_status='IMPOSSIBLE' if mid in pairednegative else 'POSSIBLE' if any(e['formal_certificate'] for e in supported) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in supported])
        for e in entries:assert any(e['proof_id'] in members[x.removesuffix('_18')+'_42']['proof_ids'] for x in m['old_model_ids'])
assert len(best)==32 and len(members)==256 and 'Ran 32 tests' in (out/'fixtures.txt').read_text(encoding='utf8');assert time.monotonic()-start<p['audit_seconds']
dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'best_fortytwo_answers_AUDIT_DERIVED.json',best);dump(out/'prior_fixed_key_diagnostics_AUDIT_DERIVED.json',diagnostics);dump(out/'member_fortytwo_projections_AUDIT_DERIVED.json',members)
dump(out/'independent_fortytwo_search_audit.json',dict(status='pass_fortytwo_tables_literal_answers_and_conditional_prior_diagnostics',P1=True,P2=True,P3=True,P4=True,P5=True,models=32,groups=42,fixtures=32,canonical_patterns=len(canonical),literal_length_eligible_pairs=pairs,fresh_counts=dict(fresh),fresh_counts_by_kind={k:dict(v) for k,v in bykind.items()},table_counts=dict(tables),negative_oracle_counts=dict(oracles),paired_native_negative_unions=sorted(pairednegative),unconfirmed_native_negative_unions=sorted(unconfirmed),best_counts_by_kind={k:{f:dict(v) for f,v in fs.items()} for k,fs in bestbykind.items()},old_key_diagnostics=len(diagnostics),literal_old_key_extensions=literal_extensions,closed_fixed_key_cylinders=conditional_closed,diagnostics_by_kind={kind:dict(collections.Counter(d['status'] for d in diagnostics if d['kind']==kind)) for kind in ['NATIVE_ROUTE_UNION','KNOWN_BLIND_BASE']},native_member_ordinary_counts=dict(collections.Counter(v['ordinary_status'] for v in members.values())),native_member_formal_counts=dict(collections.Counter(v['formal_UD_status'] for v in members.values())),all_known_generating_keys_retained=True,no_old_teacher_or_supplied_word_seed=True,no_compiler_or_table_search_import=True,no_language_or_translation_claim=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FORTYTWO_SEARCH',fresh=dict(fresh),fixed_key_cylinders_closed=conditional_closed))

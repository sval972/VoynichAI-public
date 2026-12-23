"""Raw tab-line/MISC and interval pair replay; no new pair module imported."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();out=Path('results/E723/v1');reg=load('data/metadata/E723_preregistration.json')
for n in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E723_'+n+'.json')['bindings'])
def misc(raw):
    entries=[]
    for i,item in enumerate([] if raw in ('','_') else raw.split('|')):
        key,sep,value=item.partition('=');entries.append(dict(index=i,raw=item,key=key,value=value if sep else None,well_formed=bool(sep and key)))
    malformed=[e['index'] for e in entries if not e['well_formed']];uv=[e['value'] for e in entries if e['key']=='Unsandhied'];flag=[e for e in entries if e['key']=='UnsandhiedReconstructed']
    if len(uv)>1:state='DUPLICATE_KEY'
    elif malformed:state='MALFORMED_MISC'
    elif len(uv)==0:state='MISSING_KEY'
    elif uv[0]=='':state='EMPTY_VALUE'
    elif uv[0]=='_':state='UNDERSCORE_VALUE'
    else:state='EXACTLY_ONE_NONEMPTY'
    keys=[e['key'] for e in entries]
    return dict(raw=raw,entries=entries,malformed_entry_indices=malformed,duplicate_keys=sorted({k for k in keys if keys.count(k)>1}),unsandhied_state=state,unsandhied_values=uv,usable_unsandhied=uv[0] if state=='EXACTLY_ONE_NONEMPTY' else None,reconstruction_key_present=bool(flag),reconstruction_entries=flag,reconstruction_semantics='UNKNOWN_NOT_HARDENED')
cases=load('results/E511/v1/cases.json');words=[];pairs=[];dispositions=[];rawbytes=0
for c in cases:
    assert c['folder']['role']=='PRIOR_TRAIN';path=c['body']['raw_path'];body=Path(path).read_bytes();assert sha(path)==c['body']['sha256'];rawbytes+=len(body)
    lines=body.decode('utf8').splitlines(keepends=True)
    # Source framing is literal LF, not generic Unicode line separators.
    chunks=body.decode('utf8').split('\n');lines=[x+'\n' for x in chunks[:-1]]+([chunks[-1]] if chunks[-1] else [])
    projection=load('results/E515/v1/case_'+str(c['case'])+'_full_projection.json')['result']
    for b in projection['blocks']:
        base=dict(case=c['case'],block_ordinal=b['block_ordinal'],source_path=path,source_sha256=c['body']['sha256'],group_id=c['folder']['group_id'],role='PRIOR_TRAIN')
        assert [lines[n-1] for n in b['source_line_ordinals']]==b['raw_lines']
        dispositions.append(dict(**base,status=b['status'],source_line_ordinals=b['source_line_ordinals']))
        if b['status']!='ACCEPTED_STRUCTURAL_FORM':continue
        rawrows=[]
        for line_n in b['source_line_ordinals']:
            text=lines[line_n-1].rstrip('\r\n')
            if text.startswith('#'):continue
            fields=text.split('\t');assert len(fields)==10;rawrows.append((line_n,fields))
        assert len(rawrows)==len(b['records']);byid={};rawlookup=dict(rawrows)
        for index,(line_n,fields) in enumerate(rawrows):
            if not fields[0].isdigit():continue
            identifier=int(fields[0]);w=dict(**base,analysis_id=identifier,record_index=index,source_line_ordinal=line_n,FORM=fields[1],misc=misc(fields[9]));words.append(w);byid[identifier]=w
        # Independent interval coverage of integer IDs, not surface-token pointer lookup.
        ranges={int(f[0].split('-')[0]):(int(f[0].split('-')[1]),n,f) for n,f in rawrows if '-' in f[0]}
        index=1;surface_number=0
        while index<=len(byid):
            if index in ranges:end,line_n,parent=ranges[index];kind='MWT'
            else:end=index;line_n=byid[index]['source_line_ordinal'];parent=rawlookup[line_n];kind='TOKEN'
            ids=list(range(index,end+1));children=[byid[i] for i in ids];pm=misc(parent[9]);forms=[w['FORM'] for w in children];u=[w['misc']['usable_unsandhied'] for w in children]
            complete=not any(v is None for v in u);flag=pm['reconstruction_key_present'] or any(w['misc']['reconstruction_key_present'] for w in children)
            joined=''.join(u) if complete else None;status='INCOMPLETE' if not complete else 'COMPLETE_RECONSTRUCTION_KEY_PRESENT' if flag else 'COMPLETE_UNFLAGGED'
            pairs.append(dict(**base,pair_id=str(c['case'])+':'+str(b['block_ordinal'])+':'+str(surface_number),surface_index=surface_number,surface_kind=kind,parent_source_line_ordinal=line_n,parent_FORM=parent[1],parent_misc=pm,child_analysis_ids=ids,child_source_line_ordinals=[w['source_line_ordinal'] for w in children],child_FORM=forms,child_unsandhied_values=u,child_unsandhied_states=[w['misc']['unsandhied_state'] for w in children],child_reconstruction_key_present=[w['misc']['reconstruction_key_present'] for w in children],derived_concatenated_child_FORM=''.join(forms),derived_concatenated_unsandhied=joined,FORM_equals_concatenated_child_FORM=parent[1]==''.join(forms),FORM_equals_concatenated_unsandhied=(parent[1]==joined) if complete else None,complete_child_unsandhied=complete,any_reconstruction_key_present=flag,status=status,source_layer_agreement=b['comment_vs_reconstruction'],original_orthography_or_phonology_certified=False))
            index=end+1;surface_number+=1
with gzip.open(out/'analysis_rows.jsonl.gz','rt',encoding='utf8') as f:assert words==[json.loads(x) for x in f]
with gzip.open(out/'outer_token_pairs.jsonl.gz','rt',encoding='utf8') as f:assert pairs==[json.loads(x) for x in f]
assert dispositions==load(out/'block_dispositions.json') and rawbytes==661511
def counts(ww,pp,dd):
    result=dict(analysis_rows=len(ww),outer_tokens=len(pp),block_dispositions=dict(Counter(d['status'] for d in dd)),MISC_key_occurrences=dict(Counter(e['key'] for w in ww for e in w['misc']['entries'])),U_states=dict(Counter(w['misc']['unsandhied_state'] for w in ww)),analysis_rows_with_reconstruction_key=sum(w['misc']['reconstruction_key_present'] for w in ww),pair_statuses=dict(Counter(p['status'] for p in pp)),by_surface_kind={},complete_unflagged_blocks=len({(p['case'],p['block_ordinal']) for p in pp if p['status']=='COMPLETE_UNFLAGGED'}))
    for kind in ('TOKEN','MWT'):
        r=[p for p in pp if p['surface_kind']==kind]
        result['by_surface_kind'][kind]=dict(tokens=len(r),child_analysis_rows=sum(len(p['child_analysis_ids']) for p in r),statuses=dict(Counter(p['status'] for p in r)),child_FORM_equal=sum(p['FORM_equals_concatenated_child_FORM'] for p in r),child_FORM_different=sum(not p['FORM_equals_concatenated_child_FORM'] for p in r),complete_U_equal=sum(p['FORM_equals_concatenated_unsandhied'] is True for p in r),complete_U_different=sum(p['FORM_equals_concatenated_unsandhied'] is False for p in r))
    return result
summary=load(out/'summary.json');rebuilt=counts(words,pairs,dispositions)
rebuilt.update(per_case={str(c['case']):counts([w for w in words if w['case']==c['case']],[p for p in pairs if p['case']==c['case']],[d for d in dispositions if d['case']==c['case']]) for c in cases},source_files=8,source_groups=len({c['folder']['group_id'] for c in cases}),groups_with_complete_unflagged=sorted({p['group_id'] for p in pairs if p['status']=='COMPLETE_UNFLAGGED'}),no_sandhi_causal_rule_or_language_claim=True,no_normalization_or_prior_change=True)
assert summary==rebuilt
assert len(words)==4283 and len(pairs)==2743 and summary['pair_statuses']=={'COMPLETE_RECONSTRUCTION_KEY_PRESENT':2383,'COMPLETE_UNFLAGGED':356,'INCOMPLETE':4}
assert summary['by_surface_kind']['MWT']['tokens']==913 and summary['by_surface_kind']['MWT']['child_FORM_different']==688
assert load(out/'run_receipt.json')['fixtures']==20
statuses={status:dict(pairs=sum(p['status']==status for p in pairs),equal=sum(p['status']==status and p['FORM_equals_concatenated_unsandhied'] is True for p in pairs),different=sum(p['status']==status and p['FORM_equals_concatenated_unsandhied'] is False for p in pairs)) for status in sorted({p['status'] for p in pairs})}
dump(out/'pair_status_equality_supplement.json',dict(complete_U_equality_by_status=statuses,derived_from_all_fixed_pairs=True,no_new_selection_or_rule=True))
assert time.perf_counter()-start<reg['phase_seconds']
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=20,files=8,raw_bytes_checked=661511,analysis_rows_checked=4283,outer_token_pairs_checked=2743,accepted_blocks=534,refused_blocks_preserved=1,empty_source_preserved=True,complete_unflagged_pairs=356,complete_flagged_pairs=2383,incomplete_pairs=4,MWT_tokens=913,all_raw_MISC_entries_parent_child_memberships_and_strings_replayed=True,pair_status_equality=statuses,no_phonological_original_orthography_or_language_truth=True,seconds=time.perf_counter()-start,limits='Independent raw tab-line and interval replay over earlier accepted blocks. Preserves earlier refusals, does not independently revalidate every negative-parser predicate. Provider annotation and reconstruction semantics remain uncertain.'))
print(load(out/'independent_audit.json'))

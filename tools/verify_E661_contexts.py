from pathlib import Path
import sys,collections,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E661_'+n+'.json')['bindings'])
check_guard('E661_ALL_REPEATED_CONTEXT_AUDIT')
def read(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(l) for l in f]
p=load('data/metadata/E661_preregistration.json');out=Path('results/E661/v1');split=load('data/metadata/folio_split.json')
powers=read('results/E660/v1/INPUT/native_type_powers.jsonl.gz');types={v:{r['word'] for r in powers if r['view']==v and r['representation']=='EVA_CODEPOINT' and r['power']['maximal_exponent']>1} for v in ['ZL|strict-v1','IT|strict-v1']}
records=read('results/E030/v1/records.jsonl.gz');targets=[]
for r in records:
    if r['view'] not in types or r['split']!='train':continue
    assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
    for i,w in enumerate(r['tokens']):
        if w in types[r['view']]:targets.append((r,i))
targets.sort(key=lambda x:(x[0]['view'],x[0]['locus_id'],x[1]));assert len(targets)==21
lids={r['locus_id'] for r,i in targets};rec={(r['view'],r['locus_id']):r for r in records if r['locus_id'] in lids}
elig={(r['view'],r['locus_id']):r for r in read('results/E030/v1/eligibility.jsonl.gz') if r['locus_id'] in lids}
source={}
with Path('data/processed/loci.jsonl').open(encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['split']!='train' or r['source_id'] not in ['ZL','IT'] or r['locus_id'] not in lids:continue
        assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
        k=(r['source_id'],r['locus_id']);assert k not in source;source[k]=r
got=read(out/'all_repeated_contexts.jsonl.gz');assert len(got)==len(targets);statuses=collections.Counter();cross=collections.Counter();nslots=0
for saved,(target,i) in zip(got,targets,strict=True):
    assert saved['target']==target and saved['token_index']==i and saved['word']==target['tokens'][i]
    assert saved['within_locus_position']==('first' if i==0 else 'last' if i+1==len(target['tokens']) else 'interior')
    assert [c['view'] for c in saved['contexts']]==p['views']
    for c in saved['contexts']:
        view=c['view'];r=rec.get((view,target['locus_id']));e=elig.get((view,target['locus_id']));s=source.get((view.split('|')[0],target['locus_id']))
        assert c['record']==r and c['eligibility']==e and c['processed_source_row']==s
        if s is None:
            assert r is None and e is None;status='SOURCE_LOCUS_MISSING'
            assert c['target_positions'] is None and c['same_full_tokens'] is None and c['metadata_mismatch_fields'] is None and c['token_at_original_index'] is None
        elif not e['eligible']:
            assert r is None;status='POLICY_INELIGIBLE';assert c['target_positions'] is None and c['same_full_tokens'] is None and c['metadata_mismatch_fields'] is None and c['token_at_original_index'] is None
        else:
            assert r is not None and r['split']=='train' and r['view']==view and r['locus_id']==target['locus_id']
            assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
            for k in ['page','folio_group','source_sha256','source_line_start','source_line_end']:assert r[k]==s[k]
            positions=[j for j,w in enumerate(r['tokens']) if w==saved['word']];same=r['tokens']==target['tokens'];different=[k for k in ['page','folio_group','locus_type','locator'] if r[k]!=target[k]]
            token=None if i>=len(r['tokens']) else r['tokens'][i]
            assert c['target_positions']==positions and c['same_full_tokens']==same and c['metadata_mismatch_fields']==different and c['token_at_original_index']==token
            status='FULL_LOCUS_MATCH' if same and not different else 'POSITION_MISSING' if token is None else 'TOKEN_AGREEMENT_DIFFERENT_CONTEXT' if token==saved['word'] else 'DIFFERENT_TOKEN'
        assert c['status']==status;statuses[status]+=1;nslots+=1
    other=('ZL' if target['view'].startswith('IT') else 'IT')+'|strict-v1';os=next(c['status'] for c in saved['contexts'] if c['view']==other)
    assert saved['other_strict_view']==other and saved['other_strict_status']==os;cross[os]+=1
summary=load(out/'summary.json');assert summary['status']=='COMPLETE' and summary['fixtures']==12 and summary['strict_target_occurrences']==21 and summary['policy_slots']==126==nslots and summary['union_types']==sorted(set.union(*types.values())) and summary['all_slot_status_counts']==dict(statuses) and summary['other_strict_status_counts']==dict(cross) and summary['source_loci_by_witness']==dict(collections.Counter(k[0] for k in source))
e=load(out/'training_exposure.json');assert e['all_selected_source_rows_train'] and e['selected_locus_ids']==sorted(lids) and e['source_records_retained']==len(source) and e['no_new_images_or_protected_text']
dump(out/'independent_context_audit.json',dict(status='pass_all_repeated_context_and_original_source_slots',all_complete=True,fixtures=12,strict_occurrences=21,policy_slots=126,all_slot_status_counts=dict(statuses),other_strict_status_counts=dict(cross),source_records=len(source),no_producer_import=True,no_boundary_repair_or_model_change=True));print(dict(targets=21,slots=126,other_strict=dict(cross)))


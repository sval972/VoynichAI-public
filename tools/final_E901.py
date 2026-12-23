from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_io import read,write,sha,now,verify,permit,REG,FREEZE,BASE,guard
permit();guard('OP_E901_pipeline_v1');pipeline=read(BASE+'/pipeline.json')
assert pipeline['all_owned_children_ended']
missing=[role for role in ['producer','reference'] if not (R/BASE/'run'/(role+'.json')).exists()]
f=read(FREEZE);bindings={**f['bindings'],FREEZE:sha(FREEZE)}
for p in (R/BASE/'run').iterdir():
    if p.is_file():bindings[p.relative_to(R).as_posix()]=sha(p.relative_to(R))
if missing:
    final=dict(utc=now(),P0='PARTIAL_MISSING_METADATA_ACTOR_RECEIPT',P1='UNASSESSED',
        missing_receipts=missing,bindings=bindings,all_owned_children_ended=True)
else:
    p,q=[read(BASE+'/run/'+role+'.json') for role in ['producer','reference']]
    gates=dict(two_clean_actor_exits=len(pipeline['actors'])==2 and all(x['returncode']==0 and not x['timed_out'] and x['reaped']for x in pipeline['actors']),
        role_identity=p['role']=='producer' and q['role']=='reference',different_processes=p['pid']!=q['pid'],
        no_denials=not p['denied_events'] and not q['denied_events'],
        matching_metadata_hashes=p['metadata_hashes']==q['metadata_hashes'],
        no_image_or_corpus_reads=p['raw_image_or_corpus_reads']==q['raw_image_or_corpus_reads']==0,
        independent_facts_agree=p['facts']==q['facts'])
    technical=all(gates.values())
    agree=technical and p['status']==q['status']=='RECORDED_METADATA_CONSISTENT_ONLY' and all(p['checks'].values()) and all(q['checks'].values())
    final=dict(utc=now(),P0='PASS_SCOPED_PROVENANCE' if technical else 'NOT_READY_TECHNICAL_GATE',
        P1='RECORDED_METADATA_CONSISTENT_ONLY' if agree else 'NOT_READY',prediction_pass=agree,
        prediction_was_unblinded_documentary_reconciliation=True,gates=gates,
        producer_checks=p['checks'],reference_checks=q['checks'],facts=p['facts'] if agree else None,
        original_outputs_retained=True,current_raw_frame_identity='NOT_RECHECKED',
        independent_botany_or_native_meaning_established=False,all_owned_children_ended=True,bindings=bindings)
write(BASE+'/independent_audit.json',final)
print('E901 independent final retained; read only the bounded authored summary next.')

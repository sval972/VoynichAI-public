from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E811/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='TWO_KNOWN_SYMBOLIC_DERIVATIONS_VERIFIED' and a['checked_bindings']==47 and a['mutations_rejected']==36 and a['swapped_targets_match']==[False,False]
for p,h in a['bindings'].items():assert sha(p)==h,p
s=read('results/E811/v1/audit_supervisor.json');l=read('results/E811/v1/audit_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E811_final_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
x=dict(new_acquisitions=0,new_distinct_pages=0,new_source_view_events=0,repeated_source_views=0,raw_PDF_or_PNG_reads=0,source_informed_known_development=True,cumulative_reviewed_Willis_ledger=dict(acquisitions=1,distinct_pages=49,view_events=54),full_encoder='NOT_READY',two_known_symbolic_derivations_verified=True,physical_word_reproduction_verified=False,external_paleographic_review=False,new_native_or_holdout_exposure=False,source_label_aliases=['Mere','Meere','Moore'])
with (R/'data/metadata/E811_exposure_log.json').open('x') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/OP_E811_final_v1'+s for s in ['.log','_guard.json']]
note='E811 CLOSED:two independent symbolicgeneralCVC M-e-r/M-o-r graphs matchfrozenE810knownannotations: greatM/openupcup+smallr/bar, eLEFTMIDDLE2/oRIGHTUPPER4/lighttouch/noexplicitvowel.36graphmutationsrejected, swappedtargets0/2, eraseposition2graphs->1skeleton.67finitequalifications/3realprocesscases/47-bindingseparateauditPASS/allchildrenended/guardsclean. Known-sourceinformeddevelopment/notblind/notindependentpaleography; Mere/Meere uncertaintyretained. No physicalstrokereproduction/spellingparser/fullencoder/nativekey. Zero newsourceviews/rawPDFPNG/native/holdout;ledger49distinct/54eventsunchanged. Nextprospectivefixedsix-wayB+j source-roleannotation separatelyregistered.'
print(seal('E811','reports/E811_WILLIS_TWO_CVC_DERIVATIONS_REPORT.md',note,paths,'Two known symbolic attachment derivations only; source-informed qualitative graphs, full encoder not ready',a['bindings']))

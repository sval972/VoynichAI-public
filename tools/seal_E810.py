from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E810/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P2']=='TRANSCRIPTION_PREPARATION_ONLY' and a['checked_bindings']==213 and a['pages_viewed']==[9,12,14,15,16]
for p,h in a['bindings'].items():assert sha(p)==h,p
for tag in ['OP_E810_pre_view_v1','OP_E810_final_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
x=dict(source_path='data/raw/external_methods/E805/01_entity.bin',source_sha256='a11b4ac97ec4797bd5b274c765d9cf4b41b20d79eaf63c5a55544114af3f2a05',PDF_pages=[9,12,14,15,16],DPI=216,view_events=5,all_repeated_known_development=True,new_distinct_pages=0,cumulative_reviewed_ledger=dict(acquisitions=1,distinct_pages=49,view_events=54,twice_viewed=[9,12,14,15,16],all_other_pages_once=True),full_encoder='NOT_READY',two_independent_derivations_run=False,semantic_observers=1,external_review=False,source_spelling_aliases=['Mere','Meere'],new_native_or_holdout_exposure=False,network=False,new_rendering=False,crops_or_resolution_changes=0)
with (R/'data/metadata/E810_exposure_log.json').open('x') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+s for tag in ['OP_E810_pre_view_v1','OP_E810_final_v1'] for s in ['.log','_guard.json']]
note='E810 CLOSED:fixed known-development repeatedPNG9/12/14/15/16once216dpi, zero newdistinct; M open-upcup/r horizontalbar transcribed, CVCe-leftmiddle2/o-rightupper4 matchknown Mere-or-Meere/Moore figures qualitatively. Smallr straightline/lighttouch, none tenexceptioncasesinitialM. Exactfirstlabelspelling uncertain/preserveE807original.213-binding separate scopedPASS/37finitechecks/4sourcefree stagedcases/3realprocesscontrols/107runtimehashes; allchildrenended/guardsclean. Onefile/49distinct/54events/5pagesnowtwice, one semanticobserver/noindependentwitness. TRANSCRIPTION_PREPARATION_ONLY/twoindependentderivationsNOT_YET_RUN/fullencoderNOT_READY. No rendering/crop/OCR/native/holdout. Next separatelyregistered restricted symbolicderivation test.'
print(seal('E810','reports/E810_WILLIS_CVC_TRANSCRIPTION_REPORT.md',note,paths,'Fixed repeated development transcription only; known labels and single observer; no implemented independent derivations',a['bindings']))

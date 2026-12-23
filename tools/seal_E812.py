from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E812/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='SOURCE_ROLE_HINTS_ONLY' and a['checked_bindings']==160
for p,h in a['bindings'].items():assert sha(p)==h,p
s=read('results/E812/v1/final_supervisor.json');l=read('results/E812/v1/final_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E812_final_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
x=dict(source_path='data/raw/external_methods/E805/01_entity.bin',source_sha256='a11b4ac97ec4797bd5b274c765d9cf4b41b20d79eaf63c5a55544114af3f2a05',PDF_pages=[13],DPI=216,view_events=1,repeated_known_development=True,new_distinct_pages=0,cumulative_reviewed_ledger=dict(acquisitions=1,distinct_pages=49,view_events=55,twice_viewed=[9,12,13,14,15,16],all_other_pages_once=True),manual_coordinate_hints_MEDIUM=True,numerical_measurement_run=False,role_hints_not_pixel_ownership=True,external_review=False,full_encoder='NOT_READY',new_native_or_holdout_exposure=False,network=False,new_rendering=False,crops_or_resolution_changes=0)
with (R/'data/metadata/E812_exposure_log.json').open('x') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['OP_E812_pre_view_v1','OP_E812_final_v1'] for suffix in ['.log','_guard.json']]
note='E812 CLOSED:one deliberate repeatedknown-development fullPNG13view216dpi for allsixB+j source-role annotations/Badg Bedg Bidg Bodg Budg Bdg/slots1–6 aeiou/no-vowel. Manualwholebounds+overlappingbody-affixhintsMEDIUM, notcropverified/pixelownershiptruth; no numericalmeasurement.160-binding separate scopedPASS/48finitechecks/5syntheticstagedcases/3realprocesscontrols/107runtimehashes;allchildrenended/guardsclean. Onefile/49distinct/55events, pages9/12/13/14/15/16twice/othersonce. No render/crop/OCR/native/holdout; fullencoder/nativetransferNOT_READY. Nextprospectivefrozen symmetryattachmentmeasurement withsourcefreecontrols, noE758rescue.'
print(seal('E812','reports/E812_WILLIS_SIXWAY_ROLE_ANNOTATION_REPORT.md',note,paths,'Six known source figures with manual overlapping role hints only; numerical measurement not run',a['bindings']))

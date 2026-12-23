from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1024_io as io
from tools.E1024_lifecycle import render,exact_return,runtime
def main():
 q=io.read('data/metadata/E1024_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 fixture=dict(P0='PASS_SCOPED_PROVENANCE',P1='OWNED_AUDIT',inherited_claims=3,new_claims=2,total_claims=5,new_display_instances_checked=2,old_files_copied_byte_identical=1,old_claim_table_prefix_exact=True,selected_context_constraints_pass=True,local_links_checked=4,no_new_empirical_experiment_or_figure=True,no_corpus_raw_source_coordinate_pixel_or_holdout_reads=True,same_agent_not_external_scholarly_review=True);raw=render(fixture);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
 for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
  try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
  except ValueError:pass
 huge=copy.deepcopy(fixture);huge['total_claims']=10**4096
 try:render(huge);raise RuntimeError('aggregate cap ignored')
 except ValueError:pass
 root=io.BASE+'/qualification/release_v1';io.local(root).mkdir(exist_ok=False);path=root+'/exclusive.json';io.write(path,dict(owned=True));h=io.sha(path)
 try:io.write(path,dict(replaced=True));raise RuntimeError('overwrite accepted')
 except FileExistsError:pass
 assert io.sha(path)==h and not io.local(io.PAPER).exists() and not io.local(io.BASE+'/claims.json').exists();r=runtime();assert len(r)==2 and len({v['path'] for v in r})==2
 paths=['tools/E1024_lifecycle.py','tools/qualify_E1024_release.py','tools/E1013_lifecycle.py','tools/E1013_io.py','data/metadata/E1024_qualification.json'];io.write('data/metadata/E1024_release_qualification.json',dict(utc=io.now(),status='PASS',checks=['original_whole_return_strict','whole_aggregate_cap_no_shortening','exclusive_outputs','runtime_fingerprints','actual_paper_ledger_absent'],runtime_files=r,no_actual_paper_built=True,bindings={p:io.sha(p) for p in paths}));print('E1024 audit-view/runtime/exclusive-output release qualification PASS; actual paper absent.')
if __name__=='__main__':main()

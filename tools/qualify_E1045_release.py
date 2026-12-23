from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1045_io as io,E1045_data as data
from tools.E1045_lifecycle import render,exact_return,runtime
q=io.read('data/metadata/E1045_qualification_v2.json');assert q['status']=='PASS';io.guard('OP_E1045_qualification_v2')
for p,h in q['bindings'].items():assert io.sha(p)==h
N=io.read(io.SPEC)['expected_records'];K=257;counts=data.empty_predictions()
for k in counts:
 if k!='minimum_distance_histogram':counts[k]=N
pref=dict(records=N,groups=5*N,model_segments=100000*5*N,logical_cells=256*100000*5*N,logical_distances=N*N)
second=dict(generated_header_match_unique=False,generated_supported=False,generated_same_plane=False,prediction=False)
fixture=dict(P0='PASS_SCOPED_PROVENANCE',P1='FIXED_PROVIDER_LABEL_DEVELOPMENT_CONTROL_ONLY',prediction_pass=False,secondary_prediction_pass=False,projection=dict(preflight=pref,feature_domains=dict(supported=N,unsupported=N),predictions=counts,generated_control=second,primary=False,secondary=False,provided_label_development_not_physical_or_native=False),complete_preflight_ledgers_identical=False,complete_feature_ledgers_identical=False,complete_prediction_ledgers_identical=False,inputs_identity_after=False,only_declared_TRAIN_label_control=False,physical_or_native_reference_admission=False)
base=render(fixture);digit_bound=sum(min(K,N//(10**power))for power in range(len(str(N))));histogram_bound=2+sum(len(str(k))+3 for k in range(K))+max(0,K-1)+digit_bound;maximum_bound=len(base)+histogram_bound-2;assert maximum_bound<=4096
# Every nonzero histogram count uses at least 10**power queries for its next digit.
# Their sum is at most N. This bounds all valid histograms, not sampled outcomes.
full=copy.deepcopy(fixture);hist={str(k):N//K for k in range(K)};hist['0']+=N-sum(hist.values());full['projection']['predictions']['minimum_distance_histogram']=hist;raw=render(full);assert len(raw)<=maximum_bound and exact_return(dict(exit_code=0,output=raw.decode()),raw)
for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
 try:exact_return(bad,raw);raise RuntimeError('bad whole return accepted')
 except ValueError:pass
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();paths=['tools/qualify_E1045_release.py','tools/freeze_E1045_checked_OP.py','tools/E1045_lifecycle.py','tools/E1045_data.py','data/metadata/E1045_qualification_v2.json',io.SPEC];io.write('data/metadata/E1045_release_qualification.json',dict(utc=io.now(),status='PASS',actual_source_features_or_predictions=0,all_valid_histograms_bound_argument=True,query_count=N,max_histogram_entries=K,histogram_byte_upper_bound=histogram_bound,whole_aggregate_byte_upper_bound=maximum_bound,largest_full_key_fixture_bytes=len(raw),cap=4096,strict_original_return=True,active_freeze_entry='tools/freeze_E1045_checked_OP.py',runtime_files=runtime(),bindings={p:io.sha(p)for p in paths}));print('E1045 release/whole-result bound PASS; maximum valid authored aggregate bytes',maximum_bound,'source run absent.')

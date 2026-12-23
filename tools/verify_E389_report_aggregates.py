from pathlib import Path
import sys
from fractions import Fraction as F
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
v=load('results/E389/v1/independent_validation.json');assert v['status']=='pass';records=load('results/E389/v1/all_partition_records.json');rows=[]
for threshold in [100,130,160]:
    cases=[c for c in records if c['threshold']==threshold];unique=[c for c in cases if len(c['maximal_route_indices'])==1];correct=[c for c in unique if c['routes'][c['maximal_route_indices'][0]]['partition']['same_as_source_ownership']];rows.append(dict(threshold=threshold,unique_maximum=len(unique),source_correct_maximum=len(correct),wrong_maximum=len(unique)-len(correct),no_path=sum(not c['routes'] for c in cases)))
assert rows==[dict(threshold=100,unique_maximum=61,source_correct_maximum=60,wrong_maximum=1,no_path=8),dict(threshold=130,unique_maximum=69,source_correct_maximum=69,wrong_maximum=0,no_path=0),dict(threshold=160,unique_maximum=69,source_correct_maximum=56,wrong_maximum=13,no_path=0)]
moved=[r['partition']['reassigned_foreground_pixels'] for c in records if c['threshold']==130 for r in c['routes'] if not r['partition']['same_as_source_ownership']];assert len(moved)==64 and (min(moved),max(moved))==(2,17)
c=next(c for c in records if c['id']=='t100_next_gap0_x');assert c['routes'][1]['quality']['mean']==[71091,77401] and c['routes'][2]['quality']['mean']==[48101,54008] and c['routes'][1]['partition']['reassigned_foreground_pixels']==5 and F(71091,77401)>F(48101,54008)
dump(Path('results/E389/report_aggregate_validation.json'),dict(status='pass',maxima_table=rows,primary_incorrect_routes=64,primary_reassigned_min=2,primary_reassigned_max=17,exploratory_aggregate_of_preregistered_quality_and_membership_records=True,example_checked=True));print('E389 report aggregates exact')

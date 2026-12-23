from pathlib import Path
R=Path(__file__).resolve().parents[1]
def save(name,s):(R/'tools'/name).open('x',encoding='utf8',newline='\n').write(s)
for component in ['io','worker','driver','lifecycle','owned']:
 s=(R/('tools/E1049_'+component+'.py')).read_text(encoding='utf8').replace('E1049','E1050').replace('EXACT_CROSSED_GROUP_VARIATION_ONLY','LABEL_SERIALIZATION_RANK_IDENTIFIABILITY_ONLY')
 if component=='io':s=s.replace('E1050_input_spec_v2.json','E1050_input_spec.json').replace('from tools.E1048_io import original as prior','from tools.E1049_io import original as prior')
 if component=='worker':s=s.replace(" if not owned and value is not None:assert value['sums_of_squares']['repetition']==[92,1]\n",'')
 if component=='driver':s=s.replace("  if value is not None:assert value['sums_of_squares']['repetition']==[92,1]\n",'').replace('crossed variation diagnostic ended','serialized-rank design diagnostic ended')
 if component=='lifecycle':
  s=s.replace("'tools/E1048_io.py'","'tools/E1049_io.py','tools/E1048_io.py'").replace('E1050 adaptive saved TRAIN exact crossed variation only.','E1050 saved TRAIN label/serialized-rank design only.').replace('All sums and shares are exact rational pairs [numerator,denominator].','Source ordinal is serialization, not authenticated acquisition chronology.').replace('Descriptive adaptive arithmetic, not causal variance, physical truth or decipherment.','Design aliasing is not a physical cause, native unit or decipherment.').replace('actual_source_decomposition_runs','actual_source_rank_runs').replace('before source decomposition','before source rank derivation').replace('TRAIN crossed-variation diagnostic','TRAIN serialized-rank design diagnostic')
  s=s.replace("paths=set(io.read(io.REG)['bindings'])|{io.REG}|set(deps)","paths=set(io.read(io.REG)['bindings'])|{io.REG}|set(deps)|set(q['bindings'])")
 save('E1050_'+component+'.py',s)
for old,new in [('freeze_E1049.py','freeze_E1050.py'),('issue_E1049_launch.py','issue_E1050_launch.py'),('prepare_E1049_reading.py','prepare_E1050_reading.py'),('record_E1049_reading.py','record_E1050_reading.py'),('close_E1049.py','close_E1050.py')]:save(new,(R/'tools'/old).read_text(encoding='utf8').replace('E1049','E1050'))

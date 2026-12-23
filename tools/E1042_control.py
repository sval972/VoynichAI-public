from tools import E1042_io as io
from tools.E1042_construct import construct,serialize,grammar,verify_certificate
from tools.E1042_union_B import verify as verify_union
from tools.E1042_geometry_A import segments

def execute(row,groups,witness,p,stem,role):
 count=sum(len(s)for s in segments([groups[witness[0]],groups[witness[1]]]))
 base=dict(selected_segment_count=count,generated_model_only=True,not_observed_history=True)
 if count>p['selected_segment_cap']:return dict(secondary=None,public=dict(base,status='CENSORED_SELECTED_SEGMENT_CAP'),files=None)
 c=construct(groups,witness);walk=c['merged_points'];budget=2*count*(len(walk)-1);base.update(generated_point_count=len(walk),direct_union_pair_budget=budget,original_group_count=len(groups),generated_group_count=len(groups)-1)
 if len(walk)>p['generated_point_cap']or budget>p['union_pair_cap']:return dict(secondary=None,public=dict(base,status='CENSORED_GENERATED_BOUND'),files=None)
 raw=serialize(row['header'],c['generated_groups'])
 if len(raw)>p['generated_record_cap']:return dict(secondary=None,public=dict(base,status='CENSORED_GENERATED_RECORD_BYTES'),files=None)
 verified=False
 try:
  assert (verify_certificate(groups,c)if role=='A'else verify_union(groups,c));grammar(raw,row['header'],c['generated_groups'],io.read('data/metadata/E1039_input_spec.json'));verified=True
 except AssertionError:pass
 cp=stem+'_constructed.json';bp=stem+'_generated_control.txt';io.write(cp,c);io.local(bp).open('xb').write(raw)
 return dict(secondary=verified,public=dict(base,status='VERIFIED_MODEL_GENERATED_ALTERNATIVE'if verified else'SUPPORTED_CONSTRUCTION_CHECK_FAILED',generated_record_bytes=len(raw),generated_record_SHA256=io.sha(bp)),files=dict(certificate=cp,certificate_SHA256=io.sha(cp),control=bp,control_SHA256=io.sha(bp)))

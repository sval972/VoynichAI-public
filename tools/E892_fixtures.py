import copy
from tools import E892_io as io
from tools.E883_fixtures import make as make_software,runtime_value
def make(folder,variant='good'):
 io.local(folder).mkdir();soft=make_software(folder+'/software');r=copy.deepcopy(io.read(io.REG));r.update(soft['reg']);soft['reg']=r;return dict(reg=r,software=soft,variant=variant,SYNTHETIC_NO_FONT_OR_TARGET_IMPORTS=True)
def value(inputs,mode,prefix,out):
 folder=out+'/'+mode+'_synthetic_software';io.local(folder).mkdir();v=runtime_value(inputs['software'],prefix,folder);r=inputs['reg'];identity={k:r['font_source'][k] for k in ['bytes','SHA256']};probe=dict(recipe={'SYNTHETIC_RECIPE':True,'mean':r['primary_mean'],'std':r['primary_std']},cases=[dict(name='SYNTHETIC',primary_F64_maxabs=0.,secondary_reference_maxabs=0.)],heading_layouts=[dict(lines=[dict(width=12)],exact_heading_reconstruction=True)]*4,synthetic_layout={'SYNTHETIC':True},synthetic_pixel_SHA256='a'*64,synthetic_ink_bbox=[32,32,48,48],synthetic_png_path='SYNTHETIC',actual_control_pixels_created=0,model_weight_reads_or_forwards=0,ready=True);v.update(recipe_observation=probe['recipe'],progress=dict(completed_synthetic_cases=1,completed_heading_layouts=4,synthetic_raster_saved=True),probe=probe,diagnostic=None,font_before=identity.copy(),font_after=identity.copy(),no_weights_model_or_actual_control=True)
 if mode=='producer':
  variant=inputs['variant']
  if variant=='recipe_mismatch':probe['recipe']['SYNTHETIC_RECIPE']=False
  elif variant=='normalization_error':probe['cases'][0]['primary_F64_maxabs']=.1
  elif variant=='font_changed':v['font_after']['SHA256']='0'*64
  elif variant=='actual_control':probe['actual_control_pixels_created']=1
  elif variant=='audit_denied':v['denied_audit_attempts']=[{'SYNTHETIC':True}]
  elif variant=='caught_refusal':v['diagnostic']={'code':'SYNTHETIC'};v['probe']=None
  elif variant!='good':raise ValueError('UNKNOWN_FIXTURE')
 return v

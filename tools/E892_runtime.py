from tools import E892_io as io
from tools.E888_session import begin,imports,stage,finish
def execute(mode,reg,inventory,prefix,out):
 headings=io.headings();font=reg['font_source'];ctx=begin(reg,inventory,prefix,out,[font['path']]);result=dict(probe=None,diagnostic=None,font_before=None,font_after=None,no_weights_model_or_actual_control=True,recipe_observation=None,progress=dict(completed_synthetic_cases=0,completed_heading_layouts=0,synthetic_raster_saved=False))
 try:
  with ctx['adapter']:
   modules=imports(ctx);stage(ctx,'FONT_IDENTITY');result['font_before']=io.identity(io.local(font['path']));assert result['font_before']=={k:font[k] for k in ['bytes','SHA256']}
   stage(ctx,'FIXED_FONT_AND_TRANSFORM');from PIL import Image,ImageFont,ImageDraw
   from open_clip.transform import image_transform
   current=ImageFont.truetype(str(io.local(font['path'])),size=48,layout_engine=ImageFont.Layout.BASIC);transform=image_transform(224,is_train=False,mean=reg['primary_mean'],std=reg['primary_std'])
   if mode=='producer':from tools.E892_producer import execute as probe,recipe
   else:from tools.E892_reference import execute as probe,recipe
   stage(ctx,'RECIPE_OBSERVATION');result['recipe_observation']=recipe(transform);stage(ctx,'SYNTHETIC_PROBES_AND_HEADING_METRICS');result['probe']=probe(reg,headings,current,Image,ImageDraw,modules['numpy'],modules['torch'],transform,out,result['progress']);stage(ctx,'FONT_POST_IDENTITY');result['font_after']=io.identity(io.local(font['path']));assert result['font_before']==result['font_after']
 except (ImportError,OSError,RuntimeError,ValueError,AssertionError,TypeError,AttributeError,KeyError,MemoryError) as e:result['diagnostic']=dict(type=type(e).__name__,stage=ctx['policy'].current_stage,code='FIXED_FONT_OR_PREPROCESS_REFUSED',raw_message_omitted=True)
 result.update(finish(ctx));return result

import math,struct

def f32(value):return struct.unpack('<f',struct.pack('<f',value))[0]

def calculations(v):
 a,b,x=v['A'],v['B'],v['x'];matmul=[[math.fsum(ai*bk[j] for ai,bk in zip(row,b)) for j in range(len(b[0]))] for row in a];norm=[];softmax=[];gelu=[]
 for row in x:
  mean=math.fsum(row)/len(row);variance=math.fsum((z-mean)**2 for z in row)/len(row);norm.append([(z-mean)/math.sqrt(variance+v['layer_norm_eps']) for z in row]);weights=[math.exp(z-max(row)) for z in row];den=math.fsum(weights);softmax.append([w/den for w in weights]);gelu.append([z*.5*(1+math.erf(z/math.sqrt(2))) for z in row])
 left,right=v['cosine_a'],v['cosine_b'];cosine=math.fsum(a*b for a,b in zip(left,right))/math.sqrt(math.fsum(a*a for a in left)*math.fsum(b*b for b in right))
 w,h=v['synthetic_RGB']['width'],v['synthetic_RGB']['height'];rgb=[[[f32(((17*xx+31*y+53*c)%256)/255) for xx in range(w)] for y in range(h)] for c in range(3)];normal=[[[ (z-v['RGB_mean'][c])/v['RGB_std'][c] for z in row] for row in plane] for c,plane in enumerate(rgb)]
 return dict(operations=dict(matmul=matmul,layer_norm=norm,softmax=softmax,gelu=gelu,cosine=cosine),RGB=rgb,RGB_normalized=normal,RGB_shape=[3,h,w])

def flatten(v):
 if isinstance(v,list):return [y for x in v for y in flatten(x)]
 if type(v)not in (float,int) or not math.isfinite(v):raise ValueError('finite numeric array required')
 return [v]

def shape(v):
 if not isinstance(v,list):flatten(v);return []
 if not v:raise ValueError('nonempty dimensions')
 first=shape(v[0])
 if any(shape(x)!=first for x in v):raise ValueError('ragged array')
 return [len(v)]+first

def compare(value,reference,inputs,expected_versions,expected_origin_roots):
 if value['versions']!=expected_versions:raise ValueError('runtime version identity')
 from pathlib import Path
 for name,root in expected_origin_roots.items():
  if not Path(value['origins'][name]).resolve().is_relative_to(Path(root).resolve()):raise ValueError('runtime origin identity')
 if value['network_attempts']:raise ValueError('unexpected denied network attempt')
 errors={};failures=[]
 for precision in ['float64','float32']:
  block=value['operations'][precision]
  if set(block)!=set(reference['operations']):raise ValueError('operation coverage')
  errors[precision]={}
  for name,expected in reference['operations'].items():
   actual=block[name]
   if actual['device']!='cpu' or actual['dtype']!=precision or actual['shape']!=shape(expected) or actual['shape']!=shape(actual['values']) or actual['repeat_equal']is not True:raise ValueError('tensor metadata/repeat')
   av,ev=flatten(actual['values']),flatten(expected)
   if len(av)!=len(ev):raise ValueError('shape length')
   error=max(abs(a-b) for a,b in zip(av,ev));errors[precision][name]=error
   if error>inputs[precision+'_max_abs_error']:failures.append('numeric tolerance '+precision+' '+name)
 rgb=value['RGB']
 if rgb['device']!='cpu' or rgb['dtype']!='float32' or rgb['shape']!=reference['RGB_shape'] or rgb['shape']!=shape(rgb['values']) or not rgb['contiguous'] or not rgb['repeat_equal']:raise ValueError('RGB tensor metadata')
 errors['RGB_exact_conversion']=flatten(rgb['values'])==flatten(reference['RGB'])
 if not errors['RGB_exact_conversion']:failures.append('RGB exact byte/255 float32 conversion')
 if shape(rgb['normalized_values'])!=reference['RGB_shape']:raise ValueError('RGB normalized shape')
 errors['RGB_normalized_max_abs_error']=max(abs(a-b) for a,b in zip(flatten(rgb['normalized_values']),flatten(reference['RGB_normalized'])))
 if errors['RGB_normalized_max_abs_error']>inputs['float32_max_abs_error']:failures.append('RGB normalization tolerance')
 return dict(errors=errors,failures=failures,passed=not failures)

from pathlib import Path
import sys,copy,json,math
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,now
from tools.E888_reference import schema,digest
reg=read('data/metadata/E888_preregistration.json');m=schema(reg['expected_architecture']);cases=[];assert len(m)==302 and sum(math.prod(v) for v in m.values())==149620737;cases.append('hand_registered_302_and_149620737_analytic_counts')
for k,v in {'visual.conv1.weight':[768,3,16,16],'visual.positional_embedding':[197,768],'token_embedding.weight':[49408,512],'positional_embedding':[77,512],'visual.transformer.resblocks.11.attn.in_proj_weight':[2304,768],'transformer.resblocks.11.mlp.c_proj.weight':[512,2048],'logit_scale':[]}.items():assert m[k]==v;cases.append('hand_shape_'+k)
assert set(k.split('.')[0] for k in m)=={'visual','transformer','token_embedding','positional_embedding','ln_final','text_projection','logit_scale'};cases.append('fixed_tower_prefixes')
for branch,key,value in [('vision_cfg','width',True),('vision_cfg','patch_size',0),('vision_cfg','image_size',225),('text_cfg','layers',-1),('text_cfg','heads',False),('text_cfg','vocab_size','49408')]:
 c=copy.deepcopy(reg['expected_architecture']);c[branch][key]=value
 try:schema(c)
 except (ValueError,AssertionError,TypeError):cases.append('architecture_type_or_geometry_refusal_'+key)
 else:raise AssertionError(key)
assert not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors']);out=R/'results/E888/v1';out.mkdir(parents=True);write('results/E888/v1/qualification_schema.json',dict(utc=now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,analytic_shape_map=m,analytic_shape_map_SHA256=digest(m),actual_ViT_constructions_or_weightloads=0,target_imports=0));print(json.dumps(dict(status='PASS',cases=len(cases),analytic_keys=len(m))))

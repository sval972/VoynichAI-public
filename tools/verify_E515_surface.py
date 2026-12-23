from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E515_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E515_output_binding_v1.json')['bindings']);o=Path('results/E515/v1');accepted=refused=tokens=rows=byteschecked=0
for c in load('results/E511/v1/cases.json'):
 i=c['case'];record=load(o/f'case_{i}_full_projection.json');r=record['result'];body=Path(c['body']['raw_path']).read_bytes();text=body.decode('utf8');parts=text.split('\n');physical=[v+'\n' for v in parts[:-1]]+([parts[-1]] if parts[-1] else []);assert ''.join(s for b in r['blocks'] for s in b['raw_lines']).encode('utf8')==body;assert hashlib.sha256(body).hexdigest()==record['source_sha256']==record['full_raw_roundtrip_sha256'];byteschecked+=len(body);layers=load(o/f'case_{i}_separate_text_layers.json');expectedlayers=[]
 for b in r['blocks']:
  assert b['raw_lines']==[physical[n-1] for n in b['source_line_ordinals']]
  if b['status']=='REFUSED_SCHEMA':assert b['errors'];refused+=1;continue
  if b['status']!='ACCEPTED_STRUCTURAL_FORM':continue
  wordrows=[];containers=[];commenttexts=[]
  for n,raw in zip(b['source_line_ordinals'],b['raw_lines']):
   line=raw.rstrip('\r\n')
   if line.startswith('# text = '):commenttexts.append(line[9:])
   if line.startswith('#'):continue
   fields=line.split('\t');assert len(fields)==10;id=fields[0]
   if '.' in id:continue
   if '-' in id:a,z=map(int,id.split('-'));containers.append(dict(ids=list(range(a,z+1)),kind='MWT',form=fields[1],line=n,misc=fields[9]))
   else:wordrows.append(dict(ids=[int(id)],kind='TOKEN',form=fields[1],line=n,misc=fields[9]))
  covered={j for v in containers for j in v['ids']};chosen=sorted(containers+[v for v in wordrows if v['ids'][0] not in covered],key=lambda v:v['line']);surface=[dict(source_line_ordinal=v['line'],kind=v['kind'],token_ids=v['ids'],FORM=v['form'],SpaceAfterNo='SpaceAfter=No' in v['misc'].split('|')) for v in chosen];rendered=''
  for j,v in enumerate(surface):rendered+=v['FORM']+('' if j==len(surface)-1 or v['SpaceAfterNo'] else ' ')
  assert surface==b['surface_tokens'] and rendered==b['reconstructed_FORM_text'];comment=commenttexts[0] if commenttexts else None;assert len(commenttexts)<=1 and comment==b['comment_text'];classification='NO_TEXT_COMMENT' if comment is None else 'EXACT_SOURCE_LAYER_AGREEMENT' if comment==rendered else 'SOURCE_LAYER_DIFFERENCE';assert classification==b['comment_vs_reconstruction'];expectedlayers.append(dict(block_ordinal=b['block_ordinal'],provided_sentence_id=b['provided_sentence_id'],FORM_surface_tokens=surface,FORM_RECONSTRUCTED_DEFAULT_SPACING=rendered,source_comment_text=comment,layer_agreement=classification,source_line_ordinals=b['source_line_ordinals']));accepted+=1;tokens+=len(surface);rows+=len(wordrows)
 assert layers==expectedlayers
 if i==7:assert r['status']=='NO_USABLE_TEXT' and not expectedlayers
summary=load(o/'summary.json');assert accepted==summary['accepted_blocks'] and refused==summary['refused_blocks'] and tokens==summary['surface_tokens'] and rows==summary['analysis_integer_rows'];dump(o/'independent_source_layer_audit.json',dict(status='pass',files=8,source_bytes_checked=byteschecked,accepted_blocks=accepted,refused_blocks_retained=refused,surface_tokens_checked=tokens,analysis_rows_checked=rows,all_raw_source_roundtrips=True,independent_interval_coverage_projection=True,refusal_integrity_not_independent_negative_validator=True,no_production_parser_imported=True,protected_values_closed=True))

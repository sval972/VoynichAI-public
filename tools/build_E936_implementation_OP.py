from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
reg=read('data/metadata/E936_preregistration.json')
names=['io','pixels','pixel_worker','prepare_driver','observations','observations_reference','obs_worker','final_driver','control_worker','clock'];bindings={}
for name in names:
 source='tools/E933_'+name+'.py';dest='tools/E936_'+name+'.py';assert reg['bindings'][source]==sha(source);text=(R/source).read_text('utf8').replace('E933','E936');ast.parse(text);(R/dest).open('x',encoding='utf8').write(text);bindings[source]=sha(source)
source='data/metadata/E933_view_helpers.js.txt';assert sha(source)==reg['bindings'][source]
s=(R/source).read_text('utf8').replace('E933','E936')
old="if(!result||result.detail!=='original'||typeof result.image_url!=='string'||!result.image_url.startsWith('data:image/png;base64,'))throw new Error('detail_or_PNGdataURL');\n  bytes=E936Decode64(result.image_url.slice(22));"
new="""if(!result||typeof result!=='object'||Array.isArray(result)||Object.keys(result).some(k=>k!=='image_url'&&k!=='detail')||result.detail!=='original'||typeof result.image_url!=='string')throw new Error('root_fields_or_detail');
  const prefixes=['data:image/png;base64,','data:application/octet-stream;base64,'];
  const prefix=prefixes.find(p=>result.image_url.startsWith(p));if(!prefix)throw new Error('named_MIME_prefix');
  bytes=E936Decode64(result.image_url.slice(prefix.length));"""
assert s.count(old)==1;s=s.replace(old,new)
old="detail:result.detail,payload_retained_as:expected.path"
new="detail:result.detail,returned_declared_MIME:prefix==='data:image/png;base64,'?'image/png':'application/octet-stream',presentation_MIME:'image/png',MIME_prefix_only_conversion:prefix!=='data:image/png;base64,',base64_characters_unchanged:true,payload_retained_as:expected.path"
assert s.count(old)==1;s=s.replace(old,new)
dest='data/metadata/E936_view_helpers.js.txt';(R/dest).open('x',encoding='utf8').write(s)
write('data/metadata/E936_implementation_lineage.json',dict(utc=now(),source_bindings=bindings,unchanged_original_E933_files=True,new_files_unqualified_until_new_checks=True,helper_source=source,helper_source_SHA256=sha(source),helper_delta='Exactrootfields/twonamedMIMEs/identityfirst/MIMEprefixonlypresentation receipt; SHA/base64 math unchanged',new_helper_SHA256=sha(dest),no_actual_source_decode_or_view=True))
print('E936 NEWimplementation copies created; E933 originals unchanged/unexecuted, no source pixels.')

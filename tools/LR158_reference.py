from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
from tools import LR158_io as io
PIN='ce901ab3c6a913f9e9ef94ce6d27761069f4f01c';EXPECTED=('https://huggingface.co/api/models/imageomics/bioclip/revision/'+PIN+'?blobs=true',)
DOC_PATHS={'README.md':'results/LR157/v1/run/document_00.txt','open_clip_config.json':'results/LR157/v1/run/document_01.txt'}
def expected_docs(paths=DOC_PATHS,stem=io.BASE+'/run/document_Git_reference'):
 io.local(stem).mkdir(exist_ok=False);fmt=io.owned(['git','rev-parse','--show-object-format'],stem+'/format',20);io.write(stem+'/format_terminal.json',fmt)
 if fmt['returncode']!=0 or fmt['timeout'] or fmt['stdout'].strip()!='sha1':raise ValueError('Git object format')
 out={}
 for i,(name,path) in enumerate(paths.items()):
  g=io.owned(['git','hash-object','--no-filters',str(io.local(path))],stem+'/digest_'+str(i),20);io.write(stem+'/digest_'+str(i)+'_terminal.json',g);oid=g['stdout'].strip() if g['stdout'] else ''
  if g['returncode']!=0 or g['timeout'] or len(oid)!=40 or any(c not in '0123456789abcdef' for c in oid):raise ValueError('read-only Git digest')
  out[name]=dict(size=io.local(path).stat().st_size,blobId=oid)
 return out
def entity_ready(r,b,i):
 if type(i)!=int or i!=0 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>512*1024:return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[0] or r.get('resolved_url')!=EXPECTED[0] or r.get('error')is not None or r.get('content_type') not in ('application/json','application/vnd.github+json'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def inspect(x,i,docs):
 bad=dict(ready=False,reason='PINNED_FILE_METADATA_NOT_READY',projection=None)
 if i!=0 or not isinstance(x,dict) or x.get('id')!='imageomics/bioclip' or ('modelId'in x and x['modelId']!='imageomics/bioclip') or x.get('private')is not False or x.get('sha')!=PIN:return bad
 gate=x.get('gated');rows=x.get('siblings')
 if not(gate is False or type(gate)==str and gate in ('auto','manual')) or not isinstance(rows,list) or len(rows)<1 or len(rows)>128:return bad
 names={};alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';rest=alpha+'_.-'
 for row in rows:
  name=row.get('rfilename') if isinstance(row,dict) else None
  if not isinstance(name,str) or len(name)>192 or name in names:return bad
  for part in name.split('/'):
   if part.startswith('.'):part=part[1:]
   if not part or part[0] not in alpha or any(c not in rest for c in part):return bad
  names[name]=row
 def hexstr(v,n):return isinstance(v,str) and len(v)==n and all(c in '0123456789abcdef' for c in v)
 chosen={}
 for name in ('README.md','open_clip_config.json','open_clip_pytorch_model.bin'):
  row=names.get(name)
  if not isinstance(row,dict) or type(row.get('size'))!=int or row['size']<1 or not hexstr(row.get('blobId'),40):return bad
  chosen[name]=dict(size=row['size'],blobId=row['blobId'])
  if name!='open_clip_pytorch_model.bin':
   if chosen[name]!=docs[name]:return bad
  else:
   lfs=row.get('lfs')
   if not isinstance(lfs,dict) or type(lfs.get('size'))!=int or not 0<lfs['size']<=2**31 or lfs['size']!=row['size'] or not hexstr(lfs.get('sha256'),64) or type(lfs.get('pointerSize'))!=int or not 0<lfs['pointerSize']<=1024:return bad
   chosen[name]['lfs']={k:lfs[k] for k in ('size','sha256','pointerSize')}
 return dict(ready=True,reason='PINNED_FILE_METADATA_ONLY',projection=dict(id=x['id'],foreign_model_revision=PIN,gated=gate,selected_files=chosen,documents_match_retained_LR157_Gitblob_bytes=True,weight_bytes_not_downloaded_or_verified=True,future_weight_locator='https://huggingface.co/imageomics/bioclip/resolve/'+PIN+'/open_clip_pytorch_model.bin',metadata_not_complete_terms_safety_compatibility_overlap_or_ability=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(check_scalars(decode(b)),i,expected_docs())
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_OR_DOCUMENT_CHECK_NOT_READY',projection=None)

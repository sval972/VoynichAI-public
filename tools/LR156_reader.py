from tools import LR156_io as io
def text(a):
 keys=['P0','P1','P2','P3','actual_request_starts','entity_bytes'];v={k:a[k] for k in keys};v['metadata']=[x['projection'] for x in a['analyses']];v['limits']='Source metadata only. No verified license-use permission, local execution, model ability, files/weights/preprocessing or botanical/native truth. One source metadata observation, not verified file contents or model capability.'
 s=__import__('json').dumps(v,indent=2,ensure_ascii=True)
 if not s.isascii() or len(s)>8192:raise ValueError('bounded projection not ready')
 return s+'\n'
def receipt(v,intent):
 assert set(v)=={'status','note'} and v['status'] in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 1<=len(v['note'])<=1000
 return dict(utc=io.now(),intent_sha256=intent['intent_sha256'],status=v['status'],note=v['note'],one_bounded_projection_only=True)

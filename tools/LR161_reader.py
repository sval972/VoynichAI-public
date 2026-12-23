from tools import LR161_io as io
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','actual_request_starts','entity_bytes']};v['metadata']=[x['projection'] for x in a['analyses']];v['limits']='Proposed2.24.0package metadata/dependency strings/wheel descriptor only. Not authorspin/latest/compatibility, no wheelbytes/tags/code/install/terms/model/native. Description/readmeunreviewed; sourceURLsnotfollowed. Dependencies/extras/markersunresolved; sourcehashclaimnotindependentoracle. E855partial/E853negative/E854exploratory/E847flags retained.'
 s=__import__('json').dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('bounded summary')
 return s
def receipt(v,intent):
 assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 1<=len(v['note'])<=1000;return dict(utc=io.now(),intent_sha256=intent['intent_sha256'],status=v['status'],note=v['note'],one_bounded_projection_only=True)

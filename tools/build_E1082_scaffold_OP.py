from pathlib import Path
R=Path(__file__).resolve().parents[1]
def create(path,text):
    with(R/path).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for name in ['io','driver','worker']:
    t=(R/('tools/E1068_'+name+'.py')).read_text().replace('E1068','E1082')
    if name=='io':
        a=t.index('def runtime():');b=t.index('def env():',a)
        t=t[:a]+'''def runtime():
 from tools.E1081_io import runtime as installed
 return installed()

def config_paths(c,config,out):
 assert c['mode']in ['DELIVERY','OBSERVATION']
 if c['mode']=='DELIVERY':
  assert c['target_role']in ['ENGLISH','CHARACTERY']
  assert config==BASE+'/delivery_'+c['target_role']+'.json'and out==BASE+'/delivery_run/'+c['target_role']
 else:assert config==BASE+'/analysis_config.json'and out==BASE+'/run'
 return True

def source_cap(c,s):
 assert c['mode']in ['DELIVERY','OBSERVATION']
 return s['capture_cap']if c['mode']=='DELIVERY'else s['body_cap']

'''+t[b:]
        t=t.replace('assert no_partial_backfill()',"assert no_partial_backfill()\n from tools.E1074_partial_preservation import check\n assert check()")
        t=t.replace('image_pixels_and_services_unopened=True','physical_observers=1,independent_paleographic_verification=False,word_correspondence_established=False')
        t=t.replace('EXACT RESOURCE / COMPLETE MANIFEST METADATA ONLY.','ONE OBSERVER / FIXED FIRST-PAIR GROUP CANDIDATES ONLY.')
    if name=='driver':
        t=t.replace("<=s['body_cap']","<=io.source_cap(c,s)")
        t=t.replace("assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'", "assert io.config_paths(c,config,out)")
        t=t.replace("io.local(out).mkdir(exist_ok=False)","io.local(out).mkdir(parents=True,exist_ok=False)")
    if name=='worker':
        t=t.replace("assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/'+role+'.json'", "assert io.config_paths(c,config,dest.rsplit('/',1)[0])and dest.endswith('/'+role+'.json')")
        t=t.replace("<=s['body_cap']", "<=io.source_cap(c,s)")
        t=t.replace("try:projection=importlib.import_module('tools.E1082_projection_'+role).inspect(raw,s)","""try:
 if c['mode']=='DELIVERY':
  target=next(t for t in s['targets']if t['role']==c['target_role'])
  projection=importlib.import_module('tools.E1071_delivery_'+role).inspect(raw,dict(s,**target))
 else:
  assert c['mode']=='OBSERVATION'
  projection=importlib.import_module('tools.E1082_projection_'+role).inspect(raw,s)""")
    create('tools/E1082_'+name+'.py',t)
print('E1082 fresh delivery/whole-observation process scaffold created; zero captures or pixels.')

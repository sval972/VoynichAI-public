from pathlib import Path
R=Path(__file__).resolve().parents[1]
def create(path,text):
    with(R/path).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for name in ['io','driver','decode_A','transport','context']:
    t=(R/('tools/E1069_'+name+'.py')).read_text().replace('E1069','E1081')
    if name=='io':
        a=t.index('def runtime():');b=t.index('def env():',a)
        t=t[:a]+'''def network_runtime():
 from tools.E1067_io import runtime as network
 return network()

def runtime():
 from tools.E1069_io import runtime as decoder
 return decoder()

'''+t[b:]
        t=t.replace('assert no_partial_backfill()',"assert no_partial_backfill()\n from tools.E1074_partial_preservation import check\n assert check()")
        a=t.index('def public(a):');b=t.index('def render(a):',a)
        t=t[:a]+'''def public(a):
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],targets=a['target_summaries'],distinct_retained_source_bytes=a['distinct_retained_source_bytes'],pixel_hash_cross_engine_equality_claimed=False,human_pixel_views=0)

'''+t[b:]
        t=t.replace('EXACT OVERVIEW /','FIXED FIRST-POEM PAIR /')
    if name=='driver':
        t=t.replace("assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'", "assert c['scope_target']in ['ENGLISH','CHARACTERY']and config==io.BASE+'/analysis_'+c['scope_target']+'.json'and out==io.BASE+'/run/'+c['scope_target']")
        t=t.replace("io.local(out).mkdir(exist_ok=False)","io.local(out).mkdir(parents=True,exist_ok=False)")
    if name=='decode_A':
        t=t.replace("assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/A.json'", "assert c['scope_target']in ['ENGLISH','CHARACTERY']and config==io.BASE+'/analysis_'+c['scope_target']+'.json'and dest==io.BASE+'/run/'+c['scope_target']+'/A.json'")
    create('tools/E1081_'+name+'.py',t)
t=(R/'tools/E1069_decode_B.ps1').read_text().replace('E1069','E1081')
t=t.replace("$Config -ne 'results/E1081/v1/analysis_config.json' -or $Destination -ne 'results/E1081/v1/run/B.json'", "$c.scope_target -notin @('ENGLISH','CHARACTERY') -or $Config -ne ('results/E1081/v1/analysis_'+$c.scope_target+'.json') -or $Destination -ne ('results/E1081/v1/run/'+$c.scope_target+'/B.json')")
create('tools/E1081_decode_B.ps1',t)
print('E1081 target-parameterized decoder/driver and stage-specific runtime scaffold created; zero source requests.')

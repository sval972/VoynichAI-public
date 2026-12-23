from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['driver','worker','io']:
    text=(R/('tools/E1070_'+name+'.py')).read_text().replace('E1070','E1071')
    if name in ['driver','worker']:
        text=text.replace("<=s['body_cap']","<=(s['capture_cap']if c.get('mode')=='DELIVERY'else s['body_cap'])")
        text=text.replace("assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'","assert(config,out)==((io.BASE+'/delivery_config.json',io.BASE+'/delivery_run')if c.get('mode')=='DELIVERY'else(io.BASE+'/analysis_config.json',io.BASE+'/run'))")
        text=text.replace("assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/'+role+'.json'","assert(config,dest)==((io.BASE+'/delivery_config.json',io.BASE+'/delivery_run/'+role+'.json')if c.get('mode')=='DELIVERY'else(io.BASE+'/analysis_config.json',io.BASE+'/run/'+role+'.json'))")
        text=text.replace("importlib.import_module('tools.E1071_projection_'+role)","importlib.import_module(('tools.E1071_delivery_'if c.get('mode')=='DELIVERY'else'tools.E1070_projection_')+role)")
        if name=='worker':text=text.replace("inspect(raw,s)","inspect(raw,c.get('owned_spec',s)if owned else s)")
    with(R/('tools/E1071_'+name+'.py')).open('x',encoding='utf8',newline='\n')as f:f.write(text)
print('E1071 modes reuse existing observation validators; complete retained-input worker scaffold ready, no payload decode.')

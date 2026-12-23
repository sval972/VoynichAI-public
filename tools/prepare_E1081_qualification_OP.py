from pathlib import Path
R=Path(__file__).resolve().parents[1]
def create(path,text):
    with(R/path).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for method,name in [('freeze','freeze'),('launch','launch'),('source','source'),('actual','final'),('prepare','prepare'),('record','record')]:
    create('tools/run_E1081_'+name+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1081_lifecycle import "+method+'\n'+method+'()\n')
t=(R/'tools/qualify_E1069.py').read_text().replace('E1069','E1081')
t=t.replace("s=io.read(io.SPEC);checks=0", "s=dict(io.read(io.SPEC),url=io.read(io.SPEC)['targets'][0]['url']);checks=0")
t=t.replace("for i,(name,data,dims,want)in enumerate(cases):", "cases += [('english_geometry',jpeg(size=(875,1024)),[875,1024],True),('charactery_geometry',jpeg(size=(904,1024)),[904,1024],True),('pixel_cap',jpeg(size=(2100,2000)),[2100,2000],False)]\nfor i,(name,data,dims,want)in enumerate(cases):")
t=t.replace("complete_common_contracts_identical=True,common=dict(format='JPEG',dimensions=[16,12],frame_count=1,admitted=True)","target_summaries=[],distinct_retained_source_bytes=True")
create('tools/qualify_E1081.py',t)
t=(R/'tools/qualify_E1079_context.py').read_text().replace('E1079','E1081')
create('tools/qualify_E1081_context.py',t)
print('E1081 fresh qualification and lifecycle entrypoints prepared; no source requests.')

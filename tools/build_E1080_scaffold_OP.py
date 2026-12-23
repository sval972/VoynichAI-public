from pathlib import Path
R=Path(__file__).resolve().parents[1]
def create(name,text):
    with(R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for role in ['A','B']:
    t=(R/('tools/E1068_projection_'+role+'.py')).read_text().replace('E1067_projection','E1079_projection')
    if role=='B':
        t=t.replace("if pos>=len(x)or x[pos]!='3':return False\n        pos+=1", "number=s['number']\n        if x[pos:pos+len(number)]!=number:return False\n        pos+=len(number)")
        t=t.replace("return x[pos:]=='r'", "return x[pos:]==s['side']")
    create('tools/E1080_single_'+role+'.py',t)
for name in ['worker','driver','io','lifecycle']:
    t=(R/('tools/E1068_'+name+'.py')).read_text().replace('E1068','E1080')
    if name=='io':
        t=t.replace('assert no_partial_backfill()',"assert no_partial_backfill()\n from tools.E1074_partial_preservation import check\n assert check()")
    if name=='lifecycle':
        a=t.index('def parent():');b=t.index('def freeze():',a)
        t=t[:a]+'''def parent():
 s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']<=s['body_cap']
 assert io.read('data/metadata/E1079_process_outcome.json')['primary']is True and io.read('results/E1079/v1/reading/return.json')['status']=='COMPLETE'
 assert io.read('results/E1079/report_artifact_manifest.json')['status']=='pass'
 a=io.read('results/E1078/v1/semantic_assessment.json');assert a['primary']is True and all(a['flags'].values())
 assert io.read('data/metadata/E1080_original_pattern_confirmation.json')['status']=='PASS_ORIGINAL_PATTERNS_UNCHANGED'
'''+t[b:]
        t=t.replace("paths.update(['tools/E896_common.py'", "paths.update(['tools/E1079_projection_A.py','tools/E1079_projection_B.py','tools/E1074_partial_preservation.py','tools/E896_common.py'")
        t=t.replace('parent_E1065_primary_unchanged=True','parent_E1078_and_E1079_unchanged=True')
    create('tools/E1080_'+name+'.py',t)
for method,name in [('freeze','freeze'),('launch','launch'),('actual','final'),('prepare','prepare'),('record','record')]:
    create('tools/run_E1080_'+name+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1080_lifecycle import "+method+'\n'+method+'()\n')
print('E1080 fresh single-target/profile/process/lifecycle scaffold created; no cached-source parse.')

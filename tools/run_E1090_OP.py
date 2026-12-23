from pathlib import Path
import sys,subprocess,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1090_common as io
from tools.E1010_process_tree_v2 import stop_tree
assert io.verify();io.prior.guard('OP_E1090_freeze_v1');s=io.read(io.prior.SPEC);io.local(io.BASE).mkdir(parents=True,exist_ok=False);actors=[]
for role in ['GENERATOR','A','B']:
    dest=io.BASE+'/'+('generator'if role=='GENERATOR'else role)+'.json';command=[s['BUNDLED'],'-B','-X','utf8',str(R/'tools/E1090_actor.py'),role,dest];timed=False;cleanup=None
    with io.local(io.BASE+'/'+role+'_stdout.bin').open('xb')as o,io.local(io.BASE+'/'+role+'_stderr.bin').open('xb')as e:
        p=subprocess.Popen(command,cwd=R,env=io.prior.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:code=p.wait(timeout=30)
        except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(p,io.local(io.BASE+'/'+role+'_cleanup'));code=p.wait(timeout=2)
    terminal=dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timed,cleanup=cleanup);io.write(io.BASE+'/'+role+'_terminal.json',terminal);actors.append(dict(role=role,terminal=terminal,result=dest));assert code==0 and not timed and io.local(dest).stat().st_size<131072
    result=io.read(dest);assert result['pid']==p.pid and result['parent_pid']==os.getpid()and result['role']==role
    if role=='GENERATOR':
        for name,row in result['records'].items():assert row['name']==name and io.oracle_check(io.owned(row['path']).read_bytes(),row)
w={r:io.read(io.BASE+'/'+r+'.json')['records']for r in ['A','B']};primary=io.assess(w);rows=[dict(fixture=n,role=r,font_count=w[r][n]['private']['font_count'],all_fonts_supported=w[r][n]['common']['all_page2_fonts_supported'],classifications=[v['classification']for v in w[r][n]['private']['fonts']])for n in io.NAMES for r in ['A','B']]
paths=[p.relative_to(R).as_posix()for p in io.local(io.BASE).rglob('*')if p.is_file()];a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',primary=primary,status='NESTED_FORM_FONT_COVERAGE_GAP'if primary is True else'PREDICTED_GAP_NOT_ESTABLISHED',rows=rows,actors=actors,owned_literal_object_oracles_pass=True,source_document_APIs=0,E1089_source_stages_still_held=True,all_owned_children_ended=True,bindings={p:io.sha(p)for p in paths});io.write(io.BASE+'/independent_audit.json',a)
summary=json.dumps({k:a[k]for k in ['P0','primary','status','rows','owned_literal_object_oracles_pass','source_document_APIs','E1089_source_stages_still_held','all_owned_children_ended']},sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')+b'\n';assert len(summary)<=3072;io.local(io.BASE+'/whole_metadata_ascii.txt').open('xb').write(summary);print('E1090 owned diagnostic complete; compact whole metadata prepared, no real source.')

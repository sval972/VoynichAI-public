from pathlib import Path
import sys,subprocess
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_base_tiff import classify
p=load('data/metadata/E546_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E546/qualification');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_fixed_base_tiff'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;rows=[]
for w in range(1,5):
    for h in range(1,5):
        base=dict(frame=0,width=w,height=h,mode='L',bits=[8],orientation=1,subfile_type=0,subifds=[])
        for sw in range(1,5):
            for sh in range(1,5):
                for orientation in [None,1,3]:
                    for flag in [None,0,1,3]:
                        second=dict(frame=1,width=sw,height=sh,mode='L',bits=[8],orientation=orientation,subfile_type=flag,subifds=[]);frames=[base,second];rows.append(dict(frames=frames,result=classify(frames,w,h)))
counts=Counter(row['result']['selected_frame'] is not None for row in rows);assert len(rows)==3072 and counts[True]==96 and counts[False]==2976;dump(out/'complete_metadata_cases.json',rows);dump(out/'summary.json',dict(status='pass_sourcefree_fixed_frame_zero',fixtures=12,cases=3072,accepted=96,refused=2976,native_file_access=False))

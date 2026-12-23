"""Disposition metadata only: never disclose source text, witness projections or findings."""
from pathlib import Path
import sys,re,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
base='results/E1086/v1';a=read(base+'/independent_audit.json');rows=[]
for actor in a['actors']:
    t=read(actor['terminal']);p=base+'/run/'+actor['role']+'_stderr.bin';raw=(R/p).read_bytes();text=raw.decode('utf8','replace');frames=[]
    for file,line in re.findall(r'File "([^"]+)", line (\d+)',text):
        if file.endswith('.py'):frames.append(dict(code_file=file,code_line=int(line)))
    classes=re.findall(r'^([A-Za-z_][A-Za-z_0-9]*(?:Error|Exception))(?::|$)',text,re.M)
    rows.append(dict(role=actor['role'],success=actor['success'],returncode=t['returncode'],timeout=t['timeout'],child_ended=t['child_ended'],traceback_code_frames=frames,error_classes=classes,stderr_SHA256=sha(p)))
out=dict(utc=now(),P0=a['P0'],technical_status=a['status'],all_owned_children_ended=a['all_owned_children_ended'],source_identity_after=a['source_identity_after'],actors=rows,source_text_or_projection_disclosed=False,source_window_views=0)
write('data/metadata/E1086_operational_stop_inspection.json',out);print(json.dumps(out))

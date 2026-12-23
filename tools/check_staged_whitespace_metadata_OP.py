"""Capture Git lint as source material; display no added lines or body text."""
from pathlib import Path
import sys,subprocess,re,json,hashlib,datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
tag=sys.argv[1];assert re.fullmatch(r'[A-Za-z0-9_]{1,100}',tag);folder=R/'logs/operational_lint'/tag;folder.mkdir(parents=True,exist_ok=False)
p=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);paths=[];issues=0
for name,value in [('stdout',p.stdout),('stderr',p.stderr)]:
 (folder/(name+'.bin')).open('xb').write(value)
for line in p.stdout.decode('utf8','replace').splitlines():
 m=re.fullmatch(r'(.+):(\d+): (trailing whitespace|new blank line at EOF|space before tab in indent)\.',line)
 if m:issues+=1;paths.append(m.group(1))
record=dict(utc=now(),returncode=p.returncode,issue_count=issues,paths=sorted(set(paths)),raw_outputs={name:dict(path=(folder/(name+'.bin')).relative_to(R).as_posix(),bytes=len(value),sha256=hashlib.sha256(value).hexdigest())for name,value in [('stdout',p.stdout),('stderr',p.stderr)]},raw_added_lines_not_displayed=True)
write((folder/'receipt.json').relative_to(R).as_posix(),record);print(json.dumps({k:record[k]for k in ['returncode','issue_count','paths','raw_added_lines_not_displayed']}));sys.exit(0 if p.returncode==0 else 1)

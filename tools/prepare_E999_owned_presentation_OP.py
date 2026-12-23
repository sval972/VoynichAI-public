from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
p=R/'results/E999/v1/qualification/presentation';p.mkdir(parents=True,exist_ok=False)
body='E999_OWNED_PRESENTATION_BEGIN\n';body+=''.join(hashlib.sha256(('owned-'+str(i)).encode()).hexdigest()+'\n'for i in range(62));body=body[:4096-len('\nE999_OWNED_PRESENTATION_END\n')].ljust(4096-len('\nE999_OWNED_PRESENTATION_END\n'),'x')+'\nE999_OWNED_PRESENTATION_END\n'
assert len(body)==4096 and body.isascii();file='results/E999/v1/qualification/presentation/owned_ascii.txt';(R/file).open('xb').write(body.encode('ascii'))
write('results/E999/v1/qualification/presentation/intent.json',dict(utc=now(),path=file,SHA256=sha(file),ASCII_scalars=4096,owned_only=True,not_E981_replay=True))
print('E999 owned 4096-scalar real-tool presentation qualification prepared.')

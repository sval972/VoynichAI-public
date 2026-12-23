import json
from tools.E865_reader import record

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','projection','result','byte_edition']};v['limits']='New offline retained-byte verification only; original E865HTTPmedia refusal/nativenotstarted/namededitionabsent unchanged. No network/archive/license/code parse/install/target import/weights/model/native. Shared provider/Python/hash/hardware/OS limits; no translation. E861limits/E856design/E855absences/E847flags retained.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>5000:raise ValueError('offline audit summary cap')
 return s

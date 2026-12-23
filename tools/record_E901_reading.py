from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_io import read,write,sha,now,BASE
i=read(BASE+'/reading/intent.json')
assert i['projection_SHA256']==sha(BASE+'/reading/projection.txt')
write(BASE+'/reading/return.json',dict(utc=now(),status='COMPLETE',
    intent_SHA256=sha(BASE+'/reading/intent.json'),
    projection_SHA256=i['projection_SHA256'],scalars=i['scalars'],
    note='Original bounded authored metadata summary displayed in full once, no raw folio/source-body view.'))
print('E901 authored summary COMPLETE; no rerender needed.')

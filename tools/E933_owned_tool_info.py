from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E933_io as io
i=io.read(io.BASE+'/qualification/js_helpers/tool_intent.json');v=io.read(io.BASE+'/qualification/js_helpers/vectors.json')
assert i['helpers_SHA256']==io.sha('data/metadata/E933_view_helpers.js.txt')and not io.local(io.BASE+'/owned_tool_qualification.json').exists()
print(json.dumps(dict(intent=i,vectors=v['vectors'],intent_SHA256=io.sha(io.BASE+'/qualification/js_helpers/tool_intent.json'),helper_code=io.local('data/metadata/E933_view_helpers.js.txt').read_text(encoding='utf8')),separators=(',',':')))

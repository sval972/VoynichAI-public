from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR135_link_policy import first_links
v=json.loads((R/'literature/notes/LR135/03_links.json').read_text());indices=first_links(v['links']);assert [v['links'][i]['source_link_id'] for i in indices]==[13]
print('First qualified literal read-doc link13; no qualified SearchAPIlabel, no URL inferred')

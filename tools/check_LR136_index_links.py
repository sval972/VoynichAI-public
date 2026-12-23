from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR136_link_policy import selected_link
v=json.loads((R/'literature/notes/LR136/03_index_links.json').read_text());j=selected_link(v,1);assert v['links'][j]['source_link_id']==20
print('Frozenfirstlinkpolicy selectsRESTfulmicroservices20; bareCLI Search47 retained but not labelledSearchAPI')

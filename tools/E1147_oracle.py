"""Independent page partition and before-update class integration."""
import math
from tools.E1142_profile_oracle import integrated

def support(rows):
    groups={}
    for r in rows:
        assert r['page'] and r['group'];g=groups.setdefault(r['group'],{});g[r['page']]=g.get(r['page'],0)+1
    groups={g:dict(sorted(v.items())) for g,v in sorted(groups.items())};m=sum(len(v)>1 for v in groups.values());return dict(groups=groups,physical_groups=len(groups),multipage_groups=m,singlepage_groups=len(groups)-m,passes=m>=10)

def evaluate(records,prior):
    group=integrated([r['component_logs'] for r in records],prior)['GROUP_STYLE'];pages=[]
    for page in sorted({r['page'] for r in records}):
        rs=[r for r in records if r['page']==page];lp=integrated([r['component_logs'] for r in rs],prior)['GROUP_STYLE'];pages.append(dict(page=page,lines=len(rs),source_indices=[r['source_index'] for r in rs],conditional_log_probability=lp))
    page=math.fsum(p['conditional_log_probability'] for p in pages);return dict(GROUP_conditional_log_probability=group,PAGE_conditional_log_probability=page,gain_bits=(group-page)/math.log(2),page_components=pages,singlepage_identity=len(pages)==1)

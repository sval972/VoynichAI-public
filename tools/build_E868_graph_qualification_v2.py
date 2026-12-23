from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
read('data/metadata/E868_graph_source_free_failure_v1.json');source='tools/qualify_E868_graphs.py';dest='tools/qualify_E868_graphs_v2.py';s=(R/source).read_text(encoding='utf8').replace("OUT=io.BASE+'/qualification/graphs'","OUT=io.BASE+'/qualification/graphs_v2'").replace("io.BASE+'/qualification_graphs.json'","io.BASE+'/qualification_graphs_v2.json'")
old='''evaluate('inactive_URL',inputs([node('a',deps=['b @ https://example.invalid/NEVER_FOLLOWED.whl; sys_platform == "linux"'])]),codes=[])'''
new='''evaluate('invalid_URL_marker_spacing',inputs([node('a',deps=['b @ https://example.invalid/NEVER_FOLLOWED.whl; sys_platform == "linux"'])]),False,['INVALID_REQUIREMENT'])
evaluate('inactive_URL',inputs([node('a',deps=['b @ https://example.invalid/NEVER_FOLLOWED.whl ; sys_platform == "linux"'])]),codes=[])'''
assert old in s;s=s.replace(old,new);(R/dest).open('xb').write((s.rstrip()+'\n').encode());write('data/metadata/E868_graph_qualification_v2_adapter.json',dict(utc=now(),source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),changes='additive output paths; original invalid URL spacing retained as negative, valid separating-space inactive case added; no engine or actual protocol changes',no_actual_source_requirement_evaluation=True))

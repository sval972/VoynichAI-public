"""Known-identity history only; never reads a named native payload."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write
from tools.lookup_source_history import drive
def main():
    old=load('data/metadata/E1166_proposed_sources.json');write('data/metadata/E1175_proposed_sources.json',dict(sources=old['sources'],parent_metadata_sha256=old['parent_metadata_sha256'],new_query_payload_reads_or_hashes=0))
    folder='logs/research_run_20261026/E1175_source_history';(R/folder).mkdir(parents=True,exist_ok=False);records=[]
    for i,(p,h) in enumerate(old['sources'].items()):
        out=f'{folder}/{i:03d}.json';x=drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),out);records.append(dict(path=p,sha256=h,history=out,status=x['status']))
    write('data/metadata/E1175_source_history_summary.json',dict(records=records,new_source_payload_reads_or_hashes=0,not_independence_or_first_use=True,manual_completed_review=['E1137report/protocol','E1165report/sourceclosures','E1166/E1173reports/exposurelogs','E1174original_source_exposure_log and cost closure'],known_reuse='Same392TRAINoutputs used for other targets;twoE1165frames additionally read in E1174sourcefit. All earlier passes closed0. New internal-copy observable only, no E1174models/frames/draws or closed-old endpoints.'))
    print('E1175 histories',len(records),sorted({r['status'] for r in records}),'payload reads/hashes0',flush=True)
if __name__=='__main__':main()

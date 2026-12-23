"""Read-only history lookup; never authorizes retrieval or a holdout opening."""
from pathlib import Path
import sys,json,argparse,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.OP006_contract import lookup,document_path
def drive(index_path,query,output):
    for p in [index_path,output]:assert (R/p).resolve().is_relative_to(R)
    assert not (R/output).exists();audit=R/'results/OP006/v1/independent_audit.json'
    if index_path=='data/metadata/OP006_source_history_index.json' and audit.exists():
        pinned=json.loads(audit.read_text(encoding='utf8'));assert hashlib.sha256((R/index_path).read_bytes()).hexdigest()==pinned['bindings'][index_path],'independently checked index changed'
    index=json.loads((R/index_path).read_text(encoding='utf8'));texts={};total=0
    for d in index['documents']:
        if not document_path(d['path']):raise ValueError('document allowlist')
        path=(R/d['path']).resolve();assert path.is_relative_to(R);b=path.read_bytes();assert hashlib.sha256(b).hexdigest()==d['sha256'];total+=len(b)
        if total>16*1024*1024:raise ValueError('document bound')
        texts[d['path']]=b.decode('utf8')
    out=lookup(index,query,texts);out.update(index_path=index_path,index_sha256=hashlib.sha256((R/index_path).read_bytes()).hexdigest(),metadata_only=True,raw_body_reads=0)
    with (R/output).open('x',encoding='utf8') as f:json.dump(out,f,indent=2,ensure_ascii=True);f.write('\n')
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--url');a.add_argument('--sha256');a.add_argument('--pages',nargs='*',type=int);a.add_argument('--output',required=True);a.add_argument('--index',default='data/metadata/OP006_source_history_index.json');v=a.parse_args();out=drive(v.index,dict(url=v.url,sha256=v.sha256,PDF_pages=v.pages),v.output);print(json.dumps(dict(status=out['status'],known_matches=len(out['curated_source_matches']),document_candidates=len(out['document_hits']),page_assessment=out['page_assessment'])))

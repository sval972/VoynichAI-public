"""Independent retained-entity gate, runs before either PDF container parser."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E784_reference import source_entity_ready,delivery_location
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def main():
    reg=read('data/metadata/E784_preregistration.json');base='results/E784/v1/admission';out=[];ready=False;final=None;url=reg['initial_URL_hypothesis']
    for i in range(2):
        if not (R/base/f'{i:02d}_receipt.json').exists():break
        intent=read(base+f'/{i:02d}_intent.json');r=read(base+f'/{i:02d}_receipt.json');assert intent['url']==r['url']==url and r['GET_attempts']==1
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E784/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=33554432 and sha(r['body_path'])==r['sha256']
        s=r.get('stream')
        if s:assert s['retained_bytes']==len(body) and s['sha256']==r['sha256'] and sha(s['error_graph_path'])==s['error_graph_sha256'] and not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity'] and not s['strict_wire_framing_validation_claimed']
        ready=source_entity_ready(r,body,reg['metadata_file_entry']);target=delivery_location(r,reg['identifier'],reg['literal_filename']) if i==0 else None
        decision=read(base+f'/{i:02d}_decision.json');assert decision['PDF_entity_ready']==ready and decision['normal_delivery_redirect_target']==target
        out.append(dict(index=i,HTTP_status=r.get('status'),bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),PDF_entity_ready=ready,normal_delivery_target=target))
        final=i
        if ready or target is None:break
        url=target
    assert len(list((R/base).glob('*_receipt.json')))==len(out)
    value=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_ENTITY_RECORD_ONLY',PDF_entity_ready=ready,final_index=final,records=out,before_container_parse=True,producer_imports=False,external_peer_review=False,strict_wire_validation_claimed=False)
    with (R/base/'entity_audit.json').open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(value))
if __name__=='__main__':main()

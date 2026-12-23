"""One authorised cached href projection; never prints or exports old body text."""
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import proposed_U2_link_scope as parser
REG='data/metadata/E1574_href_registration.json';AUTH='data/metadata/E1574_human_authority.json';PROTOCOL='experiments/E1574_U2_METHOD_READINESS_PROTOCOL.md';OUT='results/E1574/hrefs'


def write(path,obj):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')


def project(raw):
    assert len(raw)<=65536 and sha256(raw).hexdigest()==parser.ENTITY_SHA
    r=parser.extract(raw);assert r['entity_sha256']==parser.ENTITY_SHA and not r['visible_body_or_anchor_text_exported']
    return r


def main():
    if sys.argv[1:]==['--owned']:
        r=parser.qualify()
        try:project(b'wrong bytes')
        except AssertionError:pass
        else:raise AssertionError('wrong source hash accepted')
        r.update(wrapper_wrong_hash_refused=True,source_payload_reads=0)
        print(json.dumps(r));return
    assert len(sys.argv)==3 and sys.argv[1]=='--freeze-commit';freeze=sys.argv[2];reg=json.loads((ROOT/REG).read_text(encoding='utf8'));auth=json.loads((ROOT/AUTH).read_text(encoding='utf8'));assert auth['status']=='EXPLICIT_NEW_HUMAN_EXCEPTION_GRANTED' and auth['cached_href_reads']==1 and auth['stop_after_current_experiment'];assert reg['source']==dict(path=parser.ENTITY,url=parser.ORIGIN,sha256=parser.ENTITY_SHA,max_bytes=65536)
    assert auth['proposal_sha256']==sha256((ROOT/auth['proposal']).read_bytes()).hexdigest() and all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in reg['bindings'].items())
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1574.py','tools/proposed_U2_link_scope.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==sha256((ROOT/p).read_bytes()).hexdigest()
    write(OUT+'/intent.json',dict(freeze_commit=freeze,source=reg['source'],new_human_authority=AUTH,permitted_source_passes=1,old_visible_body_and_anchor_labels_excluded=True));t=time.monotonic();consumed=False
    try:
        consumed=True
        with (ROOT/parser.ENTITY).open('rb') as f:raw=f.read(65537)
        r=project(raw);write(OUT+'/inventory.json',r);receipt=dict(status='COMPLETE_HREF_ONLY',seconds=time.monotonic()-t,source_bytes=len(raw),source_sha256=r['entity_sha256'],source_passes_consumed=1,source_passes_remaining=0,href_rows=len(r['links']),network_GETs=0,visible_body_or_anchor_labels_exported=False,output_sha256=sha256((ROOT/OUT/'inventory.json').read_bytes()).hexdigest());write(OUT+'/complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:write(OUT+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_pass_invoked=consumed,no_retry=True));raise


if __name__=='__main__':main()

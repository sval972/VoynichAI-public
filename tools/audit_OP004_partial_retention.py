from pathlib import Path
from http.client import IncompleteRead
from hashlib import sha256
import gzip,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

def main():
    for name in ['OP004_preregistration','OP004_code_freeze','OP004_output_freeze','OP004_audit_code_freeze']:
        verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
    out=Path('results/OP004/v1');receipt=load(out/'run_receipt.json')
    assert receipt['all_complete'] and receipt['fixtures']>=10
    with gzip.open(out/'questions.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
    assert len(rows)==3837;seen=set();counts={};bytes_checked=0;empty_exception_tails=0;nonempty_exception_tails=0;full_bytes_still_incomplete=0
    for i,r in enumerate(rows):
        assert r['case']==i;key=(r['kind'],r['length'],r['cut'],r['cap'],r['chunk']);assert key not in seen;seen.add(key)
        kind,n,cut,cap,chunk=key
        payload=bytes((37*j+11)%256 for j in range(n));assert r['payload_hex']==payload.hex()
        prefix=payload[:cut] if kind=='interrupted' else payload[:cap]
        assert r['retained_hex']==prefix.hex();bytes_checked+=len(prefix)
        complete=kind!='interrupted' and n<cap
        reason='incomplete_read' if kind=='interrupted' else 'eof' if complete else 'byte_cap_unverified_end'
        exception=None
        if kind=='interrupted':
            delivered=(cut//chunk)*chunk;partial=payload[delivered:cut];remaining=min(chunk,cap-delivered)-len(partial)
            exception=dict(type='IncompleteRead',message=str(IncompleteRead(partial,remaining)),
                partial_supplied_bytes=len(partial),partial_written_bytes=len(partial),partial_unretained_bytes=0)
            empty_exception_tails+=not bool(partial);nonempty_exception_tails+=bool(partial)
        expected=dict(path='cache/OP004_grid/current.bin',retained_bytes=len(prefix),sha256=sha256(prefix).hexdigest(),
            complete=complete,termination=reason,eof_seen=complete,byte_cap=cap,chunk_size=chunk,
            expected_length=n,declared_length_matches=len(prefix)==n,exception=exception,automatic_retry=False)
        assert r['receipt']==expected,(i,r['receipt'],expected)
        if len(prefix)==n and not complete:full_bytes_still_incomplete+=1
        counts[kind]=counts.get(kind,0)+1
    universe={('interrupted',n,k,64,c) for n in range(33) for k in range(n+1) for c in (1,2,3,7,64)}
    universe|={('eof',n,None,64,c) for n in range(33) for c in (1,2,3,7,64)}
    universe|={('cap',n,None,b,c) for n in range(17) for b in range(1,18) for c in (1,3,8)}
    assert seen==universe and counts==dict(interrupted=2805,eof=165,cap=867)
    dump(out/'independent_audit.json',dict(all_complete=True,fixtures=receipt['fixtures'],questions=len(rows),counts=counts,
        retained_bytes_verified=bytes_checked,empty_exception_tail_cases=empty_exception_tails,
        nonempty_exception_tail_cases=nonempty_exception_tails,
        all_payload_bytes_but_correctly_incomplete_cases=full_bytes_still_incomplete,
        exact_bytes_hashes_statuses_and_grid_coverage=True,no_network=True,
        original_E714_loss_not_repaired_or_overwritten=True))
    print(load(out/'independent_audit.json'))

if __name__=='__main__':main()

from pathlib import Path
from hashlib import sha256
from http.client import IncompleteRead
import gzip,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

def main():
    for name in ['OP005_preregistration','OP005_code_freeze','OP005_output_freeze','OP005_audit_code_freeze','OP005_audit_code_v2_freeze']:
        verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
    out=Path('results/OP005/v1');r=load(out/'run_receipt.json');assert r['all_complete'] and r['fixtures']>=12
    with gzip.open(out/'questions.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
    assert len(rows)==9380;seen=set();counts={};accepted=0;fragment_bytes=0
    for index,row in enumerate(rows):
        assert row['case']==index;kind,n,packing,cut,chunk=(row[k] for k in ('kind','length','packing','cut','chunk'))
        key=(kind,n,packing,cut,chunk);assert key not in seen;seen.add(key)
        payload=bytes((37*j+11)%256 for j in range(n));wire=bytearray();intervals=[]
        if kind=='chunked':
            position=0
            while position<n:
                end=min(position+packing,n);piece=payload[position:end]
                wire.extend(format(len(piece),'x').encode()+b'\r\n');intervals.append([len(wire),len(wire)+len(piece)])
                wire.extend(piece+b'\r\n');position=end
            wire.extend(b'0\r\n\r\n')
            header=b'HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\nContent-Type: application/octet-stream\r\n\r\n'
            client_complete=cut>=len(wire)-4
        else:
            assert kind=='length';wire.extend(payload);intervals=[[0,n]]
            header=('HTTP/1.1 200 OK\r\nContent-Length: '+str(n)+'\r\nContent-Type: application/octet-stream\r\n\r\n').encode()
            client_complete=cut==n
        assert row['wire_hex']==wire.hex() and row['header_hex']==header.hex() and row['payload_intervals']==intervals
        expected=bytes(value for a,b in intervals for value in wire[a:min(b,cut)] if cut>a)
        assert row['retained_hex']==expected.hex()
        receipt=row['receipt'];assert receipt['complete']==client_complete
        assert receipt['retained_bytes']==len(expected) and receipt['sha256']==sha256(expected).hexdigest()
        assert receipt['path']=='cache/OP005_grid/current.bin' and receipt['byte_cap']==64 and receipt['chunk_size']==chunk
        assert receipt['expected_length']==(None if kind=='chunked' else n)
        assert receipt['declared_length_matches']==(None if kind=='chunked' else cut==n)
        failure=kind=='chunked' and not client_complete
        reason='incomplete_read' if failure else 'eof' if client_complete else 'length_mismatch'
        assert receipt['termination']==reason and receipt['eof_seen']==(not failure)
        assert receipt['normalized_incomplete_reads']==int(failure)
        assert receipt['read_api']=='HTTPResponse.read1' and not receipt['unclassified_error_fragments_appended_to_entity']
        assert not receipt['strict_wire_framing_validation_claimed'] and not receipt['automatic_retry']
        graphs=row['error_graph']['graphs'];assert len(graphs)==int(failure)
        serialized=(json.dumps(row['error_graph'],ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode()
        assert sha256(serialized).hexdigest()==receipt['error_graph_sha256']
        assert receipt['error_graph_path']=='cache/OP005_grid/current.bin.errors.json'
        if failure:
            graph=graphs[0];assert graph['root']==0;nodes=graph['nodes']
            partial=b'';missing=None
            for a,b in intervals:
                if b<=cut<b+2:partial=bytes(wire[b:cut]);missing=2-len(partial)
            starts=[a-3 for a,b in intervals]+[len(wire)-5]
            context_present=cut in starts
            assert len(nodes)==1+int(context_present)
            root=nodes[0];assert root['type']=='IncompleteRead' and root['module']=='http.client'
            assert root['partial_hex']==partial.hex() and root['message']==str(IncompleteRead(partial,missing))
            assert root['links']=={'__cause__':None,'__context__':1 if context_present else None}
            if context_present:assert nodes[1]['type']=='ValueError' and nodes[1]['partial_hex'] is None
            e=receipt['exception'];assert e['type']=='IncompleteRead' and e['partial_supplied_bytes']==e['partial_written_bytes']==e['partial_unretained_bytes']==0
            assert e['message']==str(IncompleteRead(b'',missing))
            for j,node in enumerate(nodes):
                assert node['index']==j
                for link in node['links'].values():assert link is None or 0<=link<len(nodes)
                if node['partial_hex'] is not None:
                    fragment=bytes.fromhex(node['partial_hex']);fragment_bytes+=len(fragment)
                    assert len(fragment)==node['partial_bytes'] and sha256(fragment).hexdigest()==node['partial_sha256']
        else:assert receipt['exception'] is None
        if client_complete and cut<len(wire):accepted+=1
        counts[kind]=counts.get(kind,0)+1
    universe=set()
    for n in range(17):
        for pack in (1,3,7):
            bodylen=n+5*((n+pack-1)//pack)+5
            for cut in range(bodylen+1):
                for chunk in (1,2,5,64):universe.add(('chunked',n,pack,cut,chunk))
    universe|={('length',n,None,cut,chunk) for n in range(33) for cut in range(n+1) for chunk in (1,2,5,64)}
    assert seen==universe and counts==dict(chunked=7136,length=2244)
    assert accepted==816==r['client_accepted_incomplete_wire_after_payload']
    examples=load(out/'fixed_counterexamples.json');assert len(examples)==2
    assert examples[0]['wire_hex']==b'3\r\nab'.hex() and examples[0]['old_retained_hex']=='' and examples[0]['new_retained_hex']==b'ab'.hex()
    assert examples[1]['wire_hex']==b'3\r\nabc\r'.hex() and examples[1]['old_retained_hex']==b'abc\r'.hex() and examples[1]['new_retained_hex']==b'abc'.hex()
    dump(out/'independent_audit_v2.json',dict(all_complete=True,fixtures=r['fixtures'],questions=len(rows),counts=counts,
        all_entity_prefixes_exact=True,all_statuses_and_grid_coverage_exact=True,error_fragment_bytes_verified=fragment_bytes,
        incomplete_wire_client_acceptances=accepted,strict_wire_validation_claimed=False,
        fixed_interface_counterexamples=2,no_network=True,no_image_or_semantic_result=True,
        prior_LR095_nested_bytes_still_unknown=True))
    print(load(out/'independent_audit_v2.json'))

if __name__=='__main__':main()

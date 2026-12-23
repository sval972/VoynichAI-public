"""Bound the local object sequence independently of the decoding logic."""
from bounds import require

OBJECTS = (
    ("4205e51713b21d41f8cbc8839e5be28c97598ce7","data/metadata/folio_split.json",
     14777,"72d7967b47d3924bed7f1a48cb98d5ea25362931"),
    ("862cf9be536f979e6995251a20d940c103a06724","results/E1109/v1/summary.json",
     500579,"b8770614bba299721af97e763d01fa9bd40cc44a"),
    ("6169801aebd5ebaeebca284e59523950891d581e","results/E1587/producer.json.gz",
     825970,"cb970dac24390608dce5a56c6cc54cd50b5595d0"),
    ("6169801aebd5ebaeebca284e59523950891d581e","results/E1587/auditor_candidate.json.gz",
     826009,"c85d48b5027f15a937075713450f1f4f127b6e56"),
)


def packets(read, objects=OBJECTS):
    # All tree checks first. No path-based payload requests.
    for rev,path,n,oid in objects:
        for where in (rev,'HEAD'):
            reply = read(('ls-tree','-z',where,'--',path),512)
            require(reply == ('100644 blob '+oid+'\t'+path+'\0').encode())
    for rev,path,n,oid in objects:
        yield n,oid,read(('cat-file','blob',oid),n)

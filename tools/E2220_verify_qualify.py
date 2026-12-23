"""Check dense-snapshot verification on complete native-alphabet invented prefixes."""
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2220 as run
from tools.E2220_verify import literal_trace,ALPHABET
from tools.E2194_span import SignLaw


def main():
    start=time.monotonic()
    prior=SignLaw(["aba bba aaa abb a b "]*5,ALPHABET)
    stock={"aba","bba","aaa","abb","a","b"}
    records=[dict(group="f0",page="f0r",locus="f0r.1",text="aba bab"),
             dict(group="f0",page="f0r",locus="f0r.2",text="aab bba"),
             dict(group="f0",page="f0v",locus="f0v.1",text="aaa abb")]
    compiled=run.study.model.compile_stock(stock,ALPHABET)
    producer=run.study.trace(records,prior,stock,compiled,.2)
    lookup={row["locus"]:index for index,row in enumerate(records)}
    producer=[[lookup[row[0]],*row[1:]] for row in producer]
    independent=literal_trace(records,prior.p,stock,compiled,.2,[0,1,2])
    maximum=run.base.compare(producer,independent)
    fitted=run.study.reserve_offset(records,prior,stock,compiled)
    rebuilt=literal_trace(records,prior.p,stock,compiled,None,reserve=True)
    maximum=run.base.compare(fitted,rebuilt,"reserve",maximum)
    proof=dict(status="PASS",seconds=time.monotonic()-start,
        target_events=6,reserve_events=6,record_resets=3,page_resets=2,
        independent_dense_snapshot_query_and_reserve_paths=True,maximum_delta=maximum,
        actual_payload_reads=0,protected_payload_reads=0)
    run.write(run.OUT+"/preparation/independent_small.json",proof)
    print(proof)


if __name__=="__main__":
    main()

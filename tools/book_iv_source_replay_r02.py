"""Run the independent E2388 source verifier under the custodian principal after the grade commit."""
from pathlib import Path
import json
import numpy as np
from experiments.E2388_r02 import operate,vault
from experiments.E2388_r02.ledger import once,checksum
from experiments.E2388_r02.generator import encoded
from tools.book_iv_summary_r02 import recorded
from tools.audit_e2388_source import verify


def main():
    binding=operate.release()
    grade=recorded("grade",binding)
    if len(grade)!=2:
        raise ValueError("Missing the historical grade")
    operate.role(True)
    pins=json.loads(operate.committed(operate.PKG/"resources.json"))
    def data(name):
        return operate.input_json(pins,name)
    answers=recorded("answers",binding)
    train=recorded("train",binding)
    phases=dict(train=train["fit_lines"],prefix=recorded("prefix",binding),future=recorded("future",binding),
                oracle=answers["key"],truth=answers["truth"])
    if {k:checksum(encoded(v)) for k,v in phases.items()}!=train["commitments"]:
        raise ValueError("Disclosed source phases do not reproduce initial commitments")
    rows=list(map(json.loads,operate.verified_resource(operate.PKG/"catalog.jsonl",pins["catalog"]).splitlines()))
    seed=vault.seed_record(operate.SECRET/"seed.json",binding,False)
    result=verify(seed,data("pool"),data("prior"),data("geometry"),data("refs"),np.exp2(data("tables")[2]),rows,phases)
    once(Path("results/E2388/audit/source_r02.json"),encoded(result))
    print("Custodian audit",result["checks"],result["differences"])


if __name__=="__main__":
    main()

"""E2201 authorized technical recovery, projecting an archived summary schema only."""
from tools import E2201 as study

original_full_assessment=study.full_assessment

def summary_assessment(book,vi,audit):
    full=original_full_assessment(book,vi,audit)
    return dict(support=full["support"],tests={name:dict(status=t["status"],
        **{key:t["effect"][key] for key in ("mean","range","deletion")})
        for name,t in full["tests"].items()})

study.full_assessment=summary_assessment
study.OUT="results/E2201/recovery_v1"
study.REG="data/metadata/E2201_recovery_registration.json"
study.CODE="tools/E2201_recovery.py"
study.PROTOCOL="experiments/E2201_TECHNICAL_RECOVERY_PROTOCOL.md"

if __name__=="__main__":
    study.main()

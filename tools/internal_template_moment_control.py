"""Expected generation moments of the exhaustive invented planted worlds."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def main():
    directory=ROOT/'results/preparation/20261121_internal_template'
    path=directory/'planted_joint_laws.npz'
    joint=np.load(path,allow_pickle=False)
    words=['x'+''.join(x)+'z' for x in product('ab',repeat=3)]
    sequences=np.array(list(product(range(8),repeat=4)))
    exact=np.array([(int(r[0]==r[1])+int(r[2]==r[3]))/2 for r in sequences])
    near=np.array([(int(sum(a!=b for a,b in zip(words[r[0]],words[r[1]]))==1)+
                    int(sum(a!=b for a,b in zip(words[r[2]],words[r[3]]))==1))/2
                   for r in sequences])
    adjacent=np.array([sum(int(r[i]==r[j]) for i in (0,1) for j in (2,3))/4 for r in sequences])
    # Preserve the invalid scratch expression explicitly: numpy bool addition
    # collapses the two true tests, unlike integer event-count addition.
    invalid=np.array([((r[0]==r[1])+(r[2]==r[3]))/2 for r in sequences])
    assert exact[0]==1 and invalid[0]==.5
    moments={label:dict(EXACT_PAIR=float(joint[label]@exact),
                        DISTINCT_PAIR=float(joint[label]@near),
                        ADJACENT_EXACT_PAIR=float(joint[label]@adjacent),UNFAMILIAR=0.)
             for label in joint.files}
    truth=moments['2_SITE_PAGE']
    differences={label:abs(row['DISTINCT_PAIR']-truth['DISTINCT_PAIR'])
                 for label,row in moments.items() if label!='2_SITE_PAGE'}
    assert min(differences.values())>.005
    result=dict(status='PASS',native_source_file_admissions=0,invented_only=True,
        source_sha256=sha256(path.read_bytes()).hexdigest(),expected_moments=moments,
        omitted_true_family_all_retained_models_fail_expected_near_margin=True,
        expected_near_margin=.005,smallest_wrong_expected_near_gap=min(differences.values()),
        finite_nineteen_cohort_power_claim=False,
        scratch_error_preserved=dict(status='INVALID_PRELIMINARY_NOT_USED',
            cause='numpy boolean addition in an exploratory exact-pair expression collapsed double events',
            original_expected_exact={label:float(joint[label]@invalid) for label in joint.files},
            corrected_with_explicit_integer_counts=True,native_analysis_or_original_planted_laws_changed=False))
    with (directory/'planted_generation_moments.json').open('x',encoding='utf8') as f:
        json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(dict(status='PASS',smallest_wrong_expected_near_gap=min(differences.values()),
        expected_near_margin=.005,scratch_boolean_count_error_preserved=True,native_source_file_admissions=0)))


if __name__=='__main__':main()

"""Independent within-J Gamma/class integration then complete-group J average."""
import math
from tools.E1144_oracle import count_log
from tools.E1142_profile_oracle import integrated

def evaluate(rows,folds):
    assert len(folds)==5 and [f['fold'] for f in folds]==list(range(5));parts=[]
    for f in folds:
        counts=count_log([r['K'] for r in rows],f['mu']);style=integrated([r['component_log_probabilities'][str(f['fold'])] for r in rows],f['prior_A']);parts.append(dict(fold=f['fold'],common_count_log_probability=counts,style_log_probabilities={m:style[m] for m in ('GROUP_STYLE','IID_STYLE')},full_group_log_probabilities={m:counts+style[m] for m in ('GROUP_STYLE','IID_STYLE')}))
    lps={}
    for m in ('GROUP_STYLE','IID_STYLE'):
        vs=[p['full_group_log_probabilities'][m] for p in parts];top=max(vs);lps[m]=top+math.log(math.fsum(math.exp(v-top) for v in vs)/5)
    return dict(folds=parts,full_length_record_log_probabilities=lps,gain_bits=(lps['GROUP_STYLE']-lps['IID_STYLE'])/math.log(2))

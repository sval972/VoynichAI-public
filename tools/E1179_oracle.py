"""Independent old byte-prefix projection and direct Gamma/latent mixture."""
import math
from tools.E1151_oracle import project as earlier_project,evaluate as earlier_evaluate
from tools.E1177_oracle import bootstrap
from tools.E1178_oracle import Projector

def project(lines,scope,split,alphabet):
    records=earlier_project(lines,scope,split,alphabet);out=[]
    for row in records:
        letters=''.join(row['tail'].split(' '));assert len(letters)==row['observed_glyphs'] and len(letters)<=4096
        out.append(dict(**{k:v for k,v in row.items() if k!='tail'},G_tail=letters))
    return out

def evaluate_group(rows,folds):
    original=earlier_evaluate(rows,folds);xs=[f['common_count_log_probability'] for f in original['folds']];top=max(xs);normal=top+math.log(math.fsum(math.exp(x-top) for x in xs)/5)
    conditional={m:x-normal for m,x in original['full_observed_record_log_probabilities'].items()};names=('FULL_PROFILE','EMISSION_MAIN_EFFECT');gain=(conditional[names[0]]-conditional[names[1]])/math.log(2);assert abs(gain-original['gain_bits'])<=1e-9
    return dict(**original,ensemble_count_log_probability=normal,conditional_visible_record_log_probabilities=conditional,conditional_gain_bits=gain,count_conditioned_fold_log_prior=[x-math.log(5)-normal for x in xs])

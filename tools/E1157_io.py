"""Read audited TRAIN scalar records only; reject protected/raw paths before I/O."""
import re,json,gzip,hashlib,math
from tools.E1151_io import R,load,sha,write,gz
from src.statistics.continuous_line import logsum
from fractions import Fraction as F

def allowed(path):
    if '..'in path.split('/') or ':'in path:return False
    return bool(re.fullmatch(r'results/E1155/v1/(ZL_EVA|IT_EVA)/(group_[A-Za-z0-9_]+\.json|fold[0-4]/prediction_[0-9]+\.json\.gz)',path) or re.fullmatch(r'results/E1150/v1/(ZL_EVA|IT_EVA)/fold[0-4]/kernels\.json',path))
def named(path,bindings):
    if not allowed(path) or path not in bindings:raise PermissionError('Bound TRAIN scalar/prior source only')
    b=(R/path).read_bytes();assert hashlib.sha256(b).hexdigest()==bindings[path],path;return json.loads(gzip.decompress(b) if path.endswith('.gz') else b)

def inventory(view,manifest,split,fitgroups):
    paths=sorted(p for p in manifest if re.fullmatch(f'results/E1155/v1/{view}/group_[A-Za-z0-9_]+\\.json',p));parents=[]
    for p in paths:
        g=named(p,manifest);assert split[g['group']]['split']=='train' and g['fold']in range(5) and g['group']not in fitgroups[view][str(g['fold'])];parents.append((p,g))
    assert len({g['group'] for p,g in parents})==len(parents);counts={str(f):sum(g['fold']==f for p,g in parents) for f in range(5)};ready=dict(groups=len(parents),lines=sum(g['lines'] for p,g in parents),fold_group_counts=counts,ready=all(n>=3 for n in counts.values()) and sum(g['lines'] for p,g in parents)>=100);return parents,ready

def aggregate(parents,manifest,priors,view,audit=False):
    out=[];seen=set();maxbaseline=0.;marginalchecks=0
    for path,parent in parents:
        fold=parent['fold'];rs=[];refs={path:manifest[path]}
        for i in parent['source_indices']:
            assert type(i)is int and i not in seen;seen.add(i);p=f'results/E1155/v1/{view}/fold{fold}/prediction_{i}.json.gz';r=named(p,manifest);assert r['source_index']==i and r['fold']==fold and r['group']==parent['group'] and r['analysis_role']=='train' and r['actual_glyphs_or_firstword_supplied']is False;assert r['observed_words']==r['K']-1 and r['K']>=3 and all(math.isfinite(r['component_log_probabilities'][c]) and r['component_log_probabilities'][c]<=1e-8 for c in ('A','B'));rs.append(r);refs[p]=manifest[p]
        assert len(rs)==parent['lines'] and sum(r['observed_words'] for r in rs)==parent['observed_words']
        if audit:
            sums={c:math.fsum([r['component_log_probabilities'][c] for r in reversed(rs)]) for c in ('A','B')}
        else:sums={c:math.fsum(r['component_log_probabilities'][c] for r in rs) for c in ('A','B')}
        pi=F(priors[str(fold)]);common=parent['common_count_log_probability'];baseline=common+logsum([math.log(float(pi))+sums['A'],math.log(float(1-pi))+sums['B']]);d=abs(baseline-parent['full_length_record_log_probabilities']['GROUP_STYLE']);assert d<=1e-8;maxbaseline=max(maxbaseline,d);marginalchecks+=1
        out.append(dict(group=parent['group'],fold=fold,lines=len(rs),observed_words=parent['observed_words'],class_log_sums=sums,common_count_log_probability=common,original_GROUP_log_probability=parent['full_length_record_log_probabilities']['GROUP_STYLE'],source_bindings=refs,analysis_role='train'))
    return out,dict(lines=len(seen),whole_leaf_marginal_checks=marginalchecks,max_original_GROUP_identity_residual=maxbaseline)

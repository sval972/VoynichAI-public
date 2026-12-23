"""E010 boundary pairs and fixed within-locus reference; no fitting."""
import math
from collections import Counter

def edges(tokens,mapper=None):
    if any(not t for t in tokens):raise ValueError('Empty token')
    units=[list(t) if mapper is None else mapper.encode(t)[0] for t in tokens]
    return ([u[-1] for u in units[:-1]],[u[0] for u in units[1:]])

def joint_counts(lines,rng=None):
    counts=Counter()
    for left,right in lines:
        if len(left)!=len(right):raise ValueError('Unmatched edge columns')
        right=list(right)
        if rng is not None:rng.shuffle(right)
        counts.update(zip(left,right))
    return counts

def mutual_information(counts):
    if not counts or any(not isinstance(n,int) or n<=0 for n in counts.values()):raise ValueError('Positive integer counts required')
    total=sum(counts.values());left=Counter();right=Counter()
    for (a,b),n in counts.items():left[a]+=n;right[b]+=n
    return math.fsum(n/total*math.log2(n*total/(left[a]*right[b])) for (a,b),n in sorted(counts.items()))

def summarize(raw,permuted):
    if len(permuted)<2:raise ValueError('At least two references required')
    mean=math.fsum(permuted)/len(permuted)
    sd=math.sqrt(math.fsum((v-mean)**2 for v in permuted)/(len(permuted)-1))
    return {'raw_mi_bits':raw,'permutation_mean_bits':mean,'permutation_sd_bits':sd,
      'permutation_mean_mc_se_bits':sd/math.sqrt(len(permuted)),'corrected_mi_bits':raw-mean,'permutations':len(permuted)}

def count_rows(counts):return [[a,b,n] for (a,b),n in sorted(counts.items())]

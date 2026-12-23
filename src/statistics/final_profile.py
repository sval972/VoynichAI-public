"""E095 exact ranked-support envelopes with all realizing subsets retained."""
def profile_envelope(subsets,alphabet,weights,feasible=True):
 if not feasible:return dict(feasible=False,profiles=[],coordinate_maxima=None,coordinate_attainers=[],joint_envelope_sets=[],nondominated=[])
 profiles=[]
 for subset in subsets:
  counts=sorted((weights[i] for i in subset),reverse=True)+[0]*(5-len(subset));profiles.append(dict(indices=subset,units=[alphabet[i] for i in subset],counts=counts,total=sum(counts)))
 assert profiles
 maxima=[max(p['counts'][i] for p in profiles) for i in range(5)];attainers=[[p['indices'] for p in profiles if p['counts'][i]==maxima[i]] for i in range(5)];unique=sorted({tuple(p['counts']) for p in profiles},reverse=True);frontier=[]
 for counts in unique:
  if any(all(a>=b for a,b in zip(other,counts)) and other!=counts for other in unique):continue
  frontier.append(dict(counts=list(counts),sets=[p['indices'] for p in profiles if tuple(p['counts'])==counts]))
 return dict(feasible=True,profiles=profiles,coordinate_maxima=maxima,coordinate_attainers=attainers,joint_envelope_sets=[p['indices'] for p in profiles if p['counts']==maxima],nondominated=frontier)

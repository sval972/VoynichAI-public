"""Whole-text metadata allocation; prefix groups do not certify textual kinship."""
import hashlib


def allocate(entries,commit,salt='DCS_CONTEXT_ROLE_V1'):
    if not entries or any(e.get('type')!='dir' or not e.get('name') or not e.get('path') or not e.get('sha') for e in entries):raise ValueError('Exact text-directory metadata required')
    if len({e['path'] for e in entries})!=len(entries):raise ValueError('Duplicate path')
    parents=list(range(len(entries)))
    def root(i):
        while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
        return i
    pairs=[]
    for i,a in enumerate(entries):
        for j in range(i+1,len(entries)):
            b=entries[j]
            if min(len(a['name']),len(b['name']))>=6 and (a['name'].startswith(b['name']) or b['name'].startswith(a['name'])):
                ri,rj=root(i),root(j)
                if ri!=rj:parents[rj]=ri
                pairs.append([a['path'],b['path']])
    groups={}
    for i,e in enumerate(entries):groups.setdefault(root(i),[]).append(e['path'])
    group_data={}
    for key,paths in groups.items():
        ordered=sorted(paths);signature=hashlib.sha256((salt+'\0'+'\0'.join(ordered)).encode('utf8')).hexdigest();bucket=int(signature[:16],16)%100
        group_data[key]=dict(role='PRIOR_TRAIN' if bucket<70 else 'PRIOR_VAL' if bucket<85 else 'PRIOR_FINAL',group_id=signature,bucket=bucket,group_paths=ordered)
    rows=[]
    for i,e in enumerate(entries):rows.append(dict(**e,commit=commit,source_identity=commit+':'+e['path']+':'+e['sha'],**group_data[root(i)],text_family_independence='UNKNOWN',values_exposed=False))
    return dict(rows=rows,prefix_role_coupling_pairs=pairs,groups=len(groups),text_witnesses_not_merged=True,metadata_only=True)

"""Freeze metadata-only source roles before acquiring any selected text or pixels."""
from collections import Counter

def cohort(candidates,exposed_keys,mixed_keys):
 if len(candidates)<8:raise ValueError('requires>=8closed documentary candidates')
 keys=[tuple(z['documentary_key']) for z in candidates];names=[z['filename'] for z in candidates]
 if len(set(keys))!=len(keys) or len(set(names))!=len(names):raise ValueError('candidate keys/filenames must be unique')
 if candidates!=sorted(candidates,key=lambda z:(*z['documentary_key'],z['filename'])):raise ValueError('candidate source order changed')
 if any(len(k)!=2 or not all(isinstance(v,str) and v for v in k) or k in exposed_keys or k in mixed_keys for k in keys):raise ValueError('candidate identity/exposure conflict')
 out=[]
 for rank,z in enumerate(candidates):
  if z['author_role']!='train' or z['new_pixels_or_text_acquired']:raise ValueError('originalauthor/exposure status conflict')
  role='FIT' if rank<4 else 'CAL' if rank<6 else 'FINAL_GROUPS' if rank<8 else 'UNSELECTED_CLOSED';out.append(dict(rank=rank,role=role,source=z,exact_documentary_key=z['documentary_key'],source_CONTENT_loaded=False,selected_JPEG_loaded=False,original_author_role_preserved='train',independent_scribe_certified=False,source_rights_and_policy_cleared=False))
 return out

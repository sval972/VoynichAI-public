"""Reuse a prior printed-title/author result only for exactly the same source hash."""
import json,hashlib
def verify_prior(root,reg):
 p=reg['prior_identity'];path=(root/p['audit_path']).resolve();assert path.is_relative_to(root.resolve())
 raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==p['audit_sha256']
 a=json.loads(raw);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['source_sha256']==p['source_sha256']==reg['source_sha256'] and a['printed_identity']['status']==p['status']=='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY'
 return p

"""No source access: refuse both unsafe/missing layouts before any scope mkdir."""
from pathlib import Path
import os
from tools import E889_io as io
def reject_link_or_reparse(is_link,info):
 if is_link or getattr(info,'st_file_attributes',0)&0x400:raise ValueError('SYMLINK_OR_REPARSE')
def canonical(p):
 raw=io.R/p
 if raw.absolute()!=raw.resolve() or not raw.resolve().is_relative_to(io.R):raise ValueError('LEXICAL_CANONICAL_PROJECT_PATH')
 for piece in [raw,*raw.parents]:
  if piece==io.R:break
  reject_link_or_reparse(piece.is_symlink(),None)
  try:s=piece.lstat()
  except FileNotFoundError:continue
  reject_link_or_reparse(False,s)
 return raw
def targets(out,raw):
 if not ((out==io.BASE+'/run' and raw==io.RAW) or (io.synthetic(out) and io.synthetic(raw))):raise ValueError('FIXED_OR_SYNTHETIC_NAMESPACES')
 a=canonical(out);b=canonical(raw)
 if a==b or a.is_relative_to(b) or b.is_relative_to(a):raise ValueError('DISTINCT_DISJOINT_SCOPES')
 if a.exists() or b.exists():raise ValueError('EXCLUSIVE_SCOPES_MUST_BE_ABSENT')
 return a,b
def layout(out,raw):
 a,b=targets(out,raw)
 for p in [a.parent,b.parent]:
  canonical(p)
  if not p.is_dir():raise ValueError('PARENT_DIRECTORY_MISSING_OR_NONDIR')
 return dict(out=out,raw=raw,parent_paths=[p.relative_to(io.R).as_posix() for p in [a.parent,b.parent]],parents_exist_and_ordinary=True,destinations_absent=True,no_sideeffects=True,scoped_readiness_not_race_security_proof=True)
def prepare(out,raw):
 a,b=targets(out,raw);created=[]
 for parent in [a.parent,b.parent]:
  canonical(parent)
  if not parent.exists():parent.mkdir(parents=True);created.append(parent.relative_to(io.R).as_posix())
 return dict(created_parent_endpoints=created,layout=layout(out,raw),no_source_or_scope_creation=True)

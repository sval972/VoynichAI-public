"""Bounded-memory project-file hash for additive large-payload checkpoints."""
from pathlib import Path
import hashlib
R=Path(__file__).resolve().parents[1]
def sha(path):
 p=(R/path).resolve();assert p.is_relative_to(R) and p.is_file();before=p.stat();assert before.st_size<=700*2**20;n=0;h=hashlib.sha256()
 with p.open('rb') as stream:
  while True:
   block=stream.read(65536)
   if not block:break
   n+=len(block);assert n<=700*2**20;h.update(block)
 after=p.stat();assert n==before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns;return h.hexdigest()

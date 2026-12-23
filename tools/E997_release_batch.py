import subprocess,hashlib
from pathlib import Path

def parse(raw,expected):
 cursor=0
 for path,body in expected:
  end=raw.find(b'\n',cursor)
  if end<0:raise ValueError('missing header')
  parts=raw[cursor:end].split(b' ')
  if len(parts)!=3 or parts[1]!=b'blob'or len(parts[0])not in [40,64]or any(c not in b'0123456789abcdef'for c in parts[0])or not parts[2].isdigit():raise ValueError('blob header')
  size=int(parts[2]);cursor=end+1
  if size!=len(body)or raw[cursor:cursor+size]!=body or raw[cursor+size:cursor+size+1]!=b'\n':raise ValueError('committed bytes')
  cursor+=size+1
 if cursor!=len(raw):raise ValueError('extra output')
 return True

def verify_commit(root,commit,paths,cap):
 if len(commit)!=40 or any(c not in '0123456789abcdef'for c in commit):raise ValueError('commit')
 paths=sorted(set(paths));expected=[];total=0
 for path in paths:
  if not isinstance(path,str)or any(c in path for c in ['\n','\r','\0',':'])or not(Path(root)/path).resolve().is_relative_to(Path(root).resolve()):raise ValueError('path')
  body=(Path(root)/path).read_bytes();total+=len(body)
  if total>cap:raise ValueError('release cap')
  expected.append((path,body))
 p=subprocess.run(['git','cat-file','--batch'],cwd=root,input=b''.join((commit+':'+path+'\n').encode()for path in paths),capture_output=True,timeout=120,check=True)
 assert parse(p.stdout,expected);return dict(paths=len(paths),bytes=total,complete_committed_blob_bytes_compared=True)

def qualify():
 expected=[('a',b'abc\0\xff\n'),('b',b'')];raw=b'a'*40+b' blob 6\nabc\0\xff\n\n'+b'b'*40+b' blob 0\n\n';assert parse(raw,expected)
 bad=[raw[:-1],raw+b'X',raw.replace(b'blob',b'tree',1),raw.replace(b'blob 6',b'blob 7',1),raw.replace(b'abc',b'abX',1),b'unknown missing\n',b'z'*40+raw[40:]]
 for v in bad:
  try:parse(v,expected)
  except ValueError:pass
  else:raise AssertionError('batch refusal')
 return dict(status='PASS',exact_binary_two_blob_frame=True,malformed_or_mutated_refusals=len(bad))

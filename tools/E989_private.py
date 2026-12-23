from tools import E989_io as io
def snapshot(spec):
 if type(spec)is not dict or type(spec.get('private_root'))is not str:raise ValueError('private root descriptor')
 root=io.local(spec['private_root'])
 if spec['private_root']!='data/raw/comparisons/lindemann_bowern/E989'and not root.is_relative_to(io.R/(io.BASE+'/qualification')):raise ValueError('private root namespace')
 if not root.is_dir():raise ValueError('private root missing')
 paths=[];size=0;allowed={'ownership.json'}|{role+'/'+name for role in ['producer','reference']for name in ['forward_u16le.bin','backward_u16le.bin','universal_match_u32le.bin','geometry.json']}
 for p in root.rglob('*'):
  if p.is_symlink():raise ValueError('private symlink')
  if p.is_file():
   if p.relative_to(root).as_posix()not in allowed:raise ValueError('unexpected private file')
   size+=p.stat().st_size;paths.append(p.relative_to(io.R).as_posix())
 if size>240*2**20:raise ValueError('private numerical cap')
 return {p:io.sha(p)for p in sorted(paths)}
def coordinates_equal(root):
 a=io.local(root+'/producer/universal_match_u32le.bin');b=io.local(root+'/reference/universal_match_u32le.bin')
 if not a.is_file()or not b.is_file():return False
 with a.open('rb')as left,b.open('rb')as right:
  while True:
   x=left.read(2**20);y=right.read(2**20)
   if x!=y:return False
   if not x:return True

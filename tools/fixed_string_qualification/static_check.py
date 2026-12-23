"""Read source only. Never import the harness or frozen modules. Pure helpers on small inputs."""
import ast,json,sys
from hashlib import sha256
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
base=Path(__file__).resolve().parent
script=(base/'proposal.py').read_bytes()
tree=ast.parse(script)
compile(tree,'proposal.py','exec')
names={'target','allocation','fill','digest','raw','previous'}
pure=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
assert len(pure)==len(names)
for n in pure:
    assert not any(isinstance(x,(ast.Import,ast.ImportFrom)) for x in ast.walk(n))
    assert not {x.id for x in ast.walk(n) if isinstance(x,ast.Name)}&{
        'open','subprocess','sys','os','sqlite3','P','exec','eval','load','signed_modules','check_python'}
const={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
       and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('PINS','PHASES','KERNELS')}
test={}
g=dict(json=json,sha256=sha256,read=test.__getitem__,M=2**20,**const)
exec(compile(ast.Module(pure,type_ignores=[]),'pure','exec'),g)
assert const['PHASES']==('prepare','lf','crlf','custody','produce','audit')
assert const['PINS']=='2068fd9ef9e2002b5f5cf65ee4c6129e98787c56cb67a60770df5a8cecd89de8'
pins=(base.parent/'fixed_string_r02/PINS.json').read_bytes()
assert sha256(pins).hexdigest()==const['PINS']
for name in ('limits','records','proof','projection','pipeline','fiction','producer','checker','batch','audit_batch'):
    path=base.parent/('fixed_string_bound' if name in const['KERNELS'] else 'fixed_string_r02')/(name+'.py')
    src=path.read_bytes()
    assert sha256(src).hexdigest()==json.loads(pins)[path.name]
    compile(src,path.name,'exec')
for limit in (1,48*2**20,50432199,256*2**20):
    n=g['target'](limit)
    q,r=divmod(n,22223)
    assert 48*2**20<=n<=256*2**20 and n>=limit and q>=2264
    assert g['allocation'](n,22223,22222)==q and g['allocation'](n,22223,0)==q+bool(r)
for limit in (True,0,256*2**20+1):
    try:g['target'](limit)
    except ValueError:pass
    else:raise AssertionError
for eol in (b'\n',b'\r\n'):
    small=[g['fill']({'fake_note':'ñ\n'},g['allocation'](320,3,i),eol) for i in range(3)]
    assert sum(map(len,small))==320 and all(b.endswith(eol) for b in small)
    assert all(json.loads(b)['fake_note'].startswith('ñ\n') for b in small)
p=Path('fiction-only-in-memory')
raw=g['raw']
subject='example'
for name in const['PHASES'][:2]:
    t=g['previous'](p,name,subject)
    test[p/(name+'.attempt')]=test[p/(name+'.child')]=t
    body=test[p/(name+'.result')]=b'example'
    end=test[p/(name+'.exit')]=raw([0,1,200])
    test[p/(name+'.ok')]=raw([g['digest'](t+body+end)])
g['previous'](p,'crlf',subject)
for key,value in [('lf.result',b'other'),('lf.exit',raw([76,1,200])),('prepare.ok',b'')]:
    old=test[p/key]
    test[p/key]=value
    try:g['previous'](p,'crlf',subject)
    except AssertionError:pass
    else:raise AssertionError
    test[p/key]=old
print('Static pins and tiny helper checks only',sha256(script).hexdigest())

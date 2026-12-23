"""PENDING INSPECTION. Local C8/C9 inventions only. Contains no live entry integration."""
import sys
if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize):
    raise SystemExit(81)
import time
T0=time.monotonic()
from contextlib import closing
from hashlib import sha256
import json,os,shutil,sqlite3,subprocess,threading,types
from pathlib import Path

NAME='fixture_fixed_C8C9_only_v1'
PY='85b71d8c6ec1905935f74be0c9869aae198d00e98f39df699ec66f9c5a84cecd'
PINS='2068fd9ef9e2002b5f5cf65ee4c6129e98787c56cb67a60770df5a8cecd89de8'
COUNT=22223
M=2**20
PHASES=('prepare','lf','crlf','custody','produce','audit')
KERNELS=('producer','batch','checker','audit_batch')
MEMBERS=('limits','records','proof','projection','pipeline','fiction')+KERNELS
HERE=Path(__file__).absolute().parent
CHECKS={'IT':88,'ZL':23}


def target(bound):
    if type(bound) is not int or not 0<bound<=256*2**20:raise ValueError
    return max(48*2**20,bound)


def allocation(n,count,i):
    if not 0<=i<count:raise ValueError
    q,r=divmod(n,count)
    return q+int(i<r)


def fill(row,size,terminator):
    def wire():
        return json.dumps(row,ensure_ascii=False,allow_nan=False).encode()+terminator
    padding=size-len(wire())
    if padding<0:raise ValueError
    row['fake_note']+='p'*padding
    b=wire()
    if len(b)!=size or b'\r' in b[:-len(terminator)] or b'\n' in b[:-len(terminator)]:raise ValueError
    return b


def clean(p):
    assert p.is_absolute() and '..' not in p.parts
    for x in [*reversed(p.parents),p]:
        assert not x.is_symlink() and not x.is_junction()
    assert p.resolve()==p
    return p


def read(p):
    clean(p)
    assert p.is_file() and p.stat().st_nlink==1
    return p.read_bytes()


def put(p,b):
    clean(p)
    with p.open('xb') as f:
        assert f.write(b)==len(b)
        f.flush()
        os.fsync(f.fileno())
    assert read(p)==b


def digest(b):return sha256(b).hexdigest()


def raw(obj):
    return (json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def check_python():
    assert sys.platform=='win32' and sys.version_info[:3]==(3,13,15)
    assert sqlite3.sqlite_version=='3.50.4' and sys.maxsize==2**63-1
    assert digest(read(Path(sys.executable)))==PY
    assert sys.gettrace() is None and sys.getprofile() is None


def signed_modules(box,install=None):
    p=read((install/'fixed_string_r02' if install else box)/'PINS.json')
    assert digest(p)==PINS
    if install:put(box/'PINS.json',p)
    pins=json.loads(p)
    sources={}
    for name in MEMBERS:
        file=name+'.py'
        parent=install/('fixed_string_bound' if name in KERNELS else 'fixed_string_r02') if install else box
        b=read(parent/file)
        assert digest(b)==pins[file]
        if install:put(box/file,b)
        sources[name]=b
    return sources


def load(sources,names):
    for n in names:
        assert n in MEMBERS and n not in sys.modules
        mod=types.ModuleType(n)
        mod.__file__=n+'.py'
        sys.modules[n]=mod
        exec(compile(sources[n],mod.__file__,'exec'),mod.__dict__)


def make_data(folder,length,newline):
    import records as R,projection as J,fiction as F
    folder.mkdir(exist_ok=False)
    db=folder/'fiction.db'
    stream=folder/'fiction.bin'
    meta=F.layout()
    assert len(meta)==209
    used={'IT':0,'ZL':0}
    for r in meta:
        w=r['witness']
        r['measured']=[3*r['words']]*2 if used[w]<CHECKS[w] else None
        used[w]+=1
    rb,wb,pins,checks=F.bundle(meta)
    assert checks==CHECKS
    put(folder/'allow',rb)
    put(folder/'width',wb)
    h=sha256()
    assert not os.path.lexists(db)
    with stream.open('xb') as f,closing(sqlite3.connect(db,timeout=0)) as cx:
        cx.execute('PRAGMA page_size=4096')
        cx.execute('PRAGMA temp_store=MEMORY')
        assert cx.execute('PRAGMA journal_mode=DELETE').fetchone()==('delete',)
        cx.execute(J.DDL)
        for i in range(COUNT):
            row=F.make(i,meta[i]) if i<len(meta) else F.filler(i)
            b=fill(row,allocation(length,COUNT,i),newline)
            assert f.write(b)==len(b)
            h.update(b)
            cx.execute('INSERT INTO loci VALUES (?,?,?,?,?,?,?,?,?,?)',F.sqlrow(row))
        cx.commit()
        assert cx.execute('SELECT count(*) FROM loci').fetchone()==(COUNT,)
        f.flush()
        os.fsync(f.fileno())
    assert stream.stat().st_size==length and 36859904<=db.stat().st_size<512*M
    assert set(x.name for x in folder.iterdir())=={'allow','width','fiction.db','fiction.bin'}
    return dict(pins=pins,db_size=db.stat().st_size,db_hash=R.filehash(db),
                stream_size=length,stream_hash=h.hexdigest(),count=COUNT,framing=newline.hex())


def previous(box,phase,identity):
    link=identity
    for p in PHASES[:PHASES.index(phase)]:
        ticket=raw([p,link])
        assert read(box/(p+'.attempt'))==ticket and read(box/(p+'.child'))==ticket
        result=read(box/(p+'.result'))
        exit_record=read(box/(p+'.exit'))
        rc,cpu,peak=json.loads(exit_record)
        assert rc==0 and 0<=cpu<dict(prepare=180,lf=30,crlf=30,custody=60,produce=1800,audit=1800)[p]
        assert 0<peak<(256 if p in ('lf','crlf') else 512)*M
        link=digest(ticket+result+exit_record)
        assert read(box/(p+'.ok'))==raw([link])
    return raw([phase,link])


def generation(bound):
    boxes={}
    for stem,eol in (('lf',b'\n'),('crlf',b'\r\n'),('chain',b'\r\n')):
        boxes[stem]=make_data(HERE/stem,target(bound),eol)
        assert time.process_time()<180 and shutil.disk_usage(HERE).free>=2**30
    return dict(ceiling=bound,inputs=boxes,pins=PINS,synthetic=True)


def check_result(root,stage,subject,shapes,report):
    import records as R,pipeline as P,limits as L
    names,parent,prior=P.read_history(root,stage,subject)
    start=R.regular(root/(stage+'.start')).read_bytes()
    end=R.regular(root/(stage+'.seal')).read_bytes()
    assert start==R.pack(dict(stage=stage,subject=subject,parent=parent))
    files={p:R.filehash(R.regular(root/p)) for p in P.FILES[stage]}
    assert {p.name for p in root.iterdir()}==names|set(files)|{stage+'.start',stage+'.seal'}
    assert end==R.pack(dict(stage=stage,subject=subject,parent=parent,start=R.sha(start),
                             files=files,resources=report['resources']))
    assert report['stage']==stage and report['seal']==R.sha(end)
    assert prior+report['resources']['wall']<L.WALL
    if stage=='audit':
        producer=R.strict(read(root/'producer'))
        assert R.pack(P.public(producer,shapes))==read(root/'aggregate')
        assert sum(x['words'] for x in producer.values())==2120
        assert sum(sum(r[-1] for r in x['sheet']) for x in producer.values())==74
        assert sum(sum(r[-1] for r in x['word']) for x in producer.values())==2120


def phase_run(phase,ticket,sources):
    import records as R,limits as L,projection as J,pipeline as P,fiction as F
    setup=read(HERE/'prepare.result')
    data=R.strict(setup)
    assert data['synthetic'] is True and data['pins']==PINS and L.COUNT==COUNT
    c8=phase in ('lf','crlf')
    stage='custody' if c8 else phase
    group=phase if c8 else 'chain'
    folder=clean(HERE/group)
    root=folder/'artificial'
    meta=data['inputs'][group]
    assert meta['framing']==('0a' if phase=='lf' else '0d0a')
    assert meta['count']==COUNT and meta['stream_size']==target(data['ceiling'])
    assert meta['db_size']>=36859904
    assert L.SNAPSHOT!=meta['db_hash'] and L.STREAM!=meta['stream_hash']
    # Only invented input commitments are substituted. No module bytes, caps or kernels changed.
    L.VERSION={'IT':('EvaT','a'*64),'ZL':('Eva-','b'*64)}
    L.DB_SIZE,L.SNAPSHOT,L.STREAM=meta['db_size'],meta['db_hash'],meta['stream_hash']
    subject=R.sha(R.pack(['artificial-only',group,R.sha(setup)]))
    def rows():
        return J.allowlist(read(folder/'allow'),read(folder/'width'),tuple(meta['pins']),L.SHAPES,44,CHECKS)
    approved=rows()
    def reconfirm():
        check_python()
        assert signed_modules(HERE)==sources and read(HERE/'prepare.result')==setup
        assert read(HERE/(phase+'.attempt'))==ticket and approved==rows()
        return subject
    pair=None
    if stage=='custody':
        pair=(folder/'fiction.db',folder/'fiction.bin')
        assert R.regular(pair[1]).stat().st_size==meta['stream_size']
    budget=P.Budget(root,stage,T0)
    if c8:budget.limit=min(budget.limit,30)
    done=threading.Event()
    watch=threading.Thread(target=budget.watch,args=(done,),daemon=True)
    watch.start()
    try:
        report=P.execute(stage,root,subject,approved,L.SHAPES,pair,budget,reconfirm)
        check_result(root,stage,subject,L.SHAPES,report)
        if stage=='custody':
            assert read(root/'observations')==R.pack([F.tokens(i,r['words']) for i,r in enumerate(approved)])
        final=budget.check(True)
        assert not c8 or final['peak']<256*M
        return dict(stage=stage,seal=report['seal'],checked=final,synthetic=True)
    finally:
        done.set()
        watch.join()


def child(phase,bound):
    assert HERE.name==NAME and HERE.parent.name=='tmp' and Path.cwd()==clean(HERE)
    source=read(HERE/'proposal.py')
    identity=digest(source+raw([PINS,bound]))
    ticket=previous(HERE,phase,identity)
    assert read(HERE/(phase+'.attempt'))==ticket
    put(HERE/(phase+'.child'),ticket)
    sources=signed_modules(HERE)
    load(sources,MEMBERS[:6])
    if phase=='produce':load(sources,('producer','batch'))
    if phase=='audit':load(sources,('checker','audit_batch'))
    import pipeline as P
    data=generation(bound) if phase=='prepare' else phase_run(phase,ticket,sources)
    assert read(HERE/'proposal.py')==source
    put(HERE/(phase+'.result'),raw(data))
    cpu,peak=P.resources()
    if phase in ('lf','crlf'):assert cpu<30 and peak<256*M
    else:
        import limits as L
        assert cpu<(180 if phase=='prepare' else L.CPU[phase]) and peak<L.MEMORY
    print(json.dumps([cpu,peak]),flush=True)


def supervise(phase,bound):
    assert HERE.name=='fixed_string_qualification' and Path.cwd()==clean(HERE.parents[1])
    box=clean(Path.cwd()/'tmp'/NAME)
    source=read(HERE/'proposal.py')
    identity=digest(source+raw([PINS,bound]))
    if phase=='prepare':
        assert shutil.disk_usage(Path.cwd()).free>=6*2**30
        box.mkdir(exist_ok=False)
        put(box/'proposal.py',source)
        signed_modules(box,HERE.parent)
    assert read(box/'proposal.py')==source and signed_modules(box)
    ticket=previous(box,phase,identity)
    put(box/(phase+'.attempt'),ticket)
    assert shutil.disk_usage(box).free>=2**30
    result=subprocess.run([sys.executable,'-I','-B','proposal.py','child',phase,str(bound)],
                          cwd=box,capture_output=True,stdin=subprocess.DEVNULL,
                          env={**os.environ,'TEMP':str(box),'TMP':str(box),'TMPDIR':str(box)})
    assert result.returncode==0 and not result.stderr
    cpu,peak=json.loads(result.stdout)
    assert read(box/(phase+'.child'))==ticket
    b=read(box/(phase+'.result'))
    report=json.loads(b)
    assert b==raw(report) and report['synthetic'] is True
    if phase=='prepare':assert report['ceiling']==bound
    else:
        assert report['stage']==('custody' if phase in ('lf','crlf') else phase)
        assert report['checked']['cpu']<=cpu and report['checked']['peak']<=peak
    assert previous(box,phase,identity)==ticket and read(box/'proposal.py')==source and signed_modules(box)
    ending=raw([0,cpu,peak])
    put(box/(phase+'.exit'),ending)
    put(box/(phase+'.ok'),raw([digest(ticket+b+ending)]))
    print('Invented only',phase,'verified',cpu,peak,digest(b))


if __name__=='__main__':
    try:
        check_python()
        args=sys.argv[1:]
        assert len(args) in (2,3) and args[-2] in PHASES
        phase,value=args[-2:]
        assert value==str(int(value))
        target(int(value))
        if len(args)==2:supervise(phase,int(value))
        else:
            assert args[0]=='child'
            child(phase,int(value))
    except BaseException:
        print('STOP synthetic proposal. No retry.',file=sys.stderr)
        raise SystemExit(83)

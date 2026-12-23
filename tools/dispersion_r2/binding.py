"""Inactive owner-only bindings. No attempt, switch, ticket, command line or authorized caller."""
from hashlib import sha256
import json
import subprocess as sp
from time import monotonic

CONFIG = '4391ba3162b7c279778ddb4835aab7f720f6761ba3ed935121dbd73d77ae778b'
LIMITS = {'ZL':(16,'gap'),'IT':(26,'overlap')}
# These anchors cannot be supplied by a caller. Replacement requires a reviewed
# change, an owner-frozen hash of the entry, and a separate stage-specific decision.
OWNER_ROOT = None
AUTHORIZED_STAGE = None
MANIFEST = None


def authorize(root,pin,stage):
    if (OWNER_ROOT is None or AUTHORIZED_STAGE is None or MANIFEST is None
        or root!=OWNER_ROOT or stage!=AUTHORIZED_STAGE or pin!=MANIFEST
        or stage not in ('prior','flags')):
        raise PermissionError


def constants(raw):
    if sha256(raw).hexdigest()!=CONFIG:
        raise ValueError
    d = json.loads(raw)
    assert d['authority'] is None
    spec = {k:(*p[:-1],tuple(p[-1])) for k,p in d['spec'].items()}
    ref = {k:(tuple(p),g,s) for k,(p,g,s) in d['reference'].items()}
    assert LIMITS=={k:(spec[k+'_EVA'][1],s) for k,(_,g,s) in ref.items() if g is True}
    return tuple(map(tuple,d['object_pins'])),spec,d['sizes'],tuple(t.encode() for t in d['deny']),ref


def work(root,pin,stage,doc,guards,runtime,operation):
    authorize(root,pin,stage)
    guards.need(guards.in_job())
    runtime.repo_guard(root,doc['config'])
    args = constants(guards.plain(root/'tools/dispersion_pair/historical.disabled.json').read_bytes())
    expected = [(('ls-tree','-z','-l',rev,'--',path),512)
                for original,path,n,oid in args[0] for rev in (original,'HEAD')]
    expected.extend((('cat-file','blob',oid),n) for original,path,n,oid in args[0])

    def read(command,limit):
        guards.need(expected and expected.pop(0)==(command,limit))
        runtime.repo_guard(root,doc['config'])
        deadline = monotonic()+12
        def watch():
            guards.need(monotonic()<deadline)
        p = sp.Popen([runtime.GIT,'--no-replace-objects','--no-lazy-fetch',*command],
                     cwd=root,env=runtime.env(),stdin=sp.DEVNULL,stdout=sp.PIPE,stderr=sp.PIPE,
                     close_fds=True,creationflags=sp.CREATE_NO_WINDOW)
        return guards.capture(p,limit,watch)
    value = operation(read,*args,LIMITS)
    guards.need(not expected)
    return value

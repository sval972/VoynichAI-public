"""Adversarial synthetic integration checks. Only aggregate results leave the test."""
import contextlib
import io
import json
from unittest.mock import patch
import fiction as F
import join as J
from records import need


def run():
    positive = 0
    refusals = 0
    for mode in ('valid','stream-swap','db-swap','key','transcriber','stream-duplicate',
                 'db-duplicate','ineligible','disagree','framing','pin'):
        with F.area() as d:
            args = F.build(d,mode=mode)
            trace = []
            def mark(f, name):
                def run(*a):
                    trace.append(name)
                    return f(*a)
                return run
            out = io.StringIO()
            with (patch.object(J,'pieces',mark(J.pieces,'archive')),
                  patch.object(J.P,'first',mark(J.P.first,'first')),
                  patch.object(J.P,'independent',mark(J.P.independent,'second')),
                  contextlib.redirect_stderr(out), contextlib.redirect_stdout(out)):
                result = J.receive(d,*args)
            need(not out.getvalue())
            if mode=='valid':
                need(trace == ['archive']+['first','second']*209)
                need(json.loads(result)==[F.tokens(i,r['words']) for i,r in enumerate(F.layout())])
                positive+=1
            else:
                need(result is None)
                if mode in ('db-duplicate','key','ineligible'):
                    need(trace==[])
                elif mode=='disagree':
                    need(trace==['archive']+['first','second']*208+['first'])
                else:
                    need(trace==['archive'])
                refusals+=1
        need(not d.exists())
    for mode in ('read','eof','change','second','sql-bytes','journal','db-hash','receipt','eof-after'):
        with F.area() as d:
            bundle,pin,arc = F.build(d)
            original,second = J.pieces,J.P.independent
            calls = []
            def feed(path):
                for b in original(path):
                    if mode=='eof':
                        return
                    yield b
                if mode=='read':
                    raise OSError('injected')
                if mode=='change':
                    with path.open('ab') as f:
                        f.write(b'!')
                if mode=='journal':
                    (d/'toy.db-wal').touch()
            def mismatch(*args):
                ans = second(*args)
                calls.append(True)
                if len(calls)==209:
                    if mode=='second':
                        ans[-1] = 'xyz'
                    if mode=='eof-after':
                        raise EOFError
                return ans
            query = J.BOTH
            if mode=='sql-bytes':
                query = query.replace('SELECT record_json,',"SELECT record_json||' ',")
            if mode=='db-hash':
                pin='0'*64
            if mode=='receipt':
                bundle = (bundle[0],bundle[1]+b' ',*bundle[2:])
            out = io.StringIO()
            with (patch.object(J,'pieces',feed),patch.object(J.P,'independent',mismatch),
                  patch.object(J,'BOTH',query),
                  contextlib.redirect_stderr(out),contextlib.redirect_stdout(out)):
                need(J.receive(d,bundle,pin,arc) is None)
            need(not out.getvalue())
            need(len(calls)==(209 if mode in ('second','eof-after','change','journal') else 0))
            refusals+=1
        need(not d.exists())
    return positive,refusals


if __name__=='__main__':
    print(run())

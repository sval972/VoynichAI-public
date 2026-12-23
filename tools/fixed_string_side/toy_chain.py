"""In-memory countermodel only. No path or input arguments and no corpus loader."""
import hashlib
import io
import json
import sqlite3


def test():
    assert __debug__
    def row(t,value):
        return dict(source_id='TOY',locus_id='fiction',transcriber=t,content=value)
    def wire(a):
        return (json.dumps(a,ensure_ascii=False)+'\r\n').encode('utf8')
    def sha(b):
        return hashlib.sha256(b).digest()
    # Distinct pair vs triple keys. The ignored line deliberately cannot be parsed.
    chosen=row(None,'\u00e9')
    line=wire(chosen)
    ignored=b'\xffignored\r\n'
    other=wire(row('B','invented'))
    db=sqlite3.connect(':memory:')
    db.execute('create table demo(s text,l text,t text not null,payload text,primary key(s,l,t))')
    def populate(rows):
        db.execute('delete from demo')
        db.executemany('insert into demo values (?,?,?,?)',rows)
    selected=('TOY','fiction','',json.dumps(chosen))
    def verify(stream,expected):
        rows=db.execute('select t,payload from demo where s=? and l=?',selected[:2]).fetchall()
        if len(rows)!=1:
            return False
        t,value=rows[0]
        a=json.loads(value)
        if (a['source_id'],a['locus_id'],a['transcriber'] or '')!=(*selected[:2],t) or json.dumps(a)!=value:
            return False
        target=sha(wire(a))
        whole=hashlib.sha256()
        hits=0
        for raw in stream:
            whole.update(raw)
            hits+=sha(raw)==target
        return whole.digest()==expected and hits==1
    def run(data,expected=None):
        return verify(io.BytesIO(data),sha(data if expected is None else expected))
    populate([selected])
    assert run(ignored+line)
    assert not run(ignored+line+line)
    assert not run(ignored+line,line+ignored)
    assert not run(line.replace(b'\r\n',b'\n'))
    assert not run((json.dumps(chosen)+'\r\n').encode())
    assert not run(wire(dict(reversed(list(chosen.items())))))
    assert run(ignored+line+other)  # Undetectable deletion of the other transcriber from the simulated DB.
    populate([selected,('TOY','fiction','B',json.dumps(row('B','invented')))])
    assert not run(ignored+line+other)
    populate([('TOY','fiction','B',selected[-1])])
    assert not run(line)
    db.close()
    print('toy byte checks passed; membership alone cannot authenticate pair uniqueness')


if __name__=='__main__':
    test()

from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc_frame as f,check_sheet_pair_input as q
def row(w,t,j='1'):
    x=q.made(w,text=t,num=j)
    return (x|dict(raw_text=t,paragraph_start=False,paragraph_end=False,effective_variables={},
              source_line_start=int(j),_serial=int(j)),'q1-1','1')
def check():
    q.test()
    a=row('IT','abc.d.efghi')
    b=row('ZL','ab.cd.efghi')
    data=f.project([a,b])[0]
    assert data[0]['cuts']==[3,4]
    for t in ['abcd.e.fghi','a,bc,def.ghi','ab.cd,efg.hi','a.b.cdefghi']:
        assert f.project([a,row('ZL',t)])[0]==data
    assert f.project([a,row('ZL','abc.d.efghi','2')])[0]==[]
    assert f.project([a,(b[0]|dict(locus_type='P1'),*b[1:])])[0]==[]
    for change in [dict(folio_group='other'),dict(split='test')]:
        try:f.project([a,(b[0]|change,*b[1:])])
        except (AssertionError,ValueError):continue
        raise AssertionError
    q.reject(lambda:f.project([a,b,b]))
    assert f.project([a,row('ZL','a.b.cdefg?i')])[0]==[]
    x=f.project([a,b],True)
    assert x[2]==[[True,[1,0]]]
    f.summary(data+[data[0]|dict(page='p2',sheet='h',cuts=[1,5])])
    print('guard, blind substitutions, ownership, duplicate and offset checks passed')
if __name__=='__main__':check()

"""Interpret locked receiver marks only. Group-level counts, no form output."""
import sys
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_withholding as w
import irish_discovery_evidence as old
m=w.m


def compare(c,rows,tags,selected):
    seen=defaultdict(set)
    for word,lemma,feat in tags.values():
        if lemma!='_':
            seen[word].add(lemma)
    out=defaultdict(Counter)
    for i,j,l,a,b,h in rows:
        if not h:
            continue
        word,lemma,features=tags[i,j]
        assert word==c+b
        flag=('HPref' if c=='h' else 'Ecl') in old.forms(features)
        if lemma==word:
            cat='lexical'
        elif lemma!=b:
            cat='other'
        else:
            cat='attested' if b in seen[b] else 'bare_missing'
        known=b[0] in (m.V if c=='h' else {'c'})
        included=b[0] in selected
        for key in ['all','on' if included else 'off','expected' if known else 'outside',
                    ('on' if included else 'off')+('/expected' if known else '/outside')]:
            out[key][cat]+=1
            out[key][cat+'_flag']+=int(flag)
            out[key]['ambiguous']+=int(len(seen[word])>1 or len(seen[b])>1)
            out[key]['marks']+=1
            out[key]['flag']+=int(flag)
    return dict(out)


def run():
    learned=w.read('classes')
    surface=w.read('surface')
    rows,_,tags=w.data(True)
    out={}
    for d,r in ('NA','AN'):
        for c in 'hg':
            k=d+c
            selected=set(learned[k]['selected'])
            z=surface[k]['opening']
            ref=m.V if c=='h' else {'c'}
            test=rows[r+c]
            obj=compare(c,test,tags[r],selected)
            assert obj['all']['marks']==z['full']['unrestricted']['marks']
            assert obj.get('on',{}).get('marks',0)==z['full']['included']['marks']
            obj['active_disagreement']=sorted(set(z['active'])&(selected^ref))
            keep=[x for x in test if x[4][0] in ref]
            obj['expected_opening']=m.score(keep,learned[k]['cue'])
            if c=='h':
                fixed=w.arm(test,[x[2][-1] in m.V for x in test])
                assert fixed['exact']==m.read('transfer')[d+'/h/open/unique/vowels']['full']['exact']
                obj['fixed_vowel_ending']=fixed
            out[k]=obj
    w.save('evidence',out)


def toys():
    v=[(0,1,'a','a','ca',1),(0,2,'s','s','da',1),(0,3,'a','a','da',1),(0,4,'a','a','fo',1)]
    tags={(0,i+1):t for i,t in enumerate([('gca','ca','Form=A,Ecl'),('gda','da','_'),
            ('gda','gda','_'),('gfo','foe','Form=Ecl'),('ca','ca','_')])}
    a=compare('g',v,tags,{'c'})
    assert a['on']['attested_flag']==1 and a['outside']['bare_missing']==1
    assert a['off']['lexical']==1 and a['all']['ambiguous']==2 and a['off']['other_flag']==1
    print('known-change controls passed')


if __name__=='__main__':
    assert __debug__
    {'invented':toys,'evidence':run}[sys.argv[1]]()

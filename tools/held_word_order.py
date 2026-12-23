"""External texts only. Separate key replay, calibration and exact-order grading."""
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
from math import prod
from pathlib import Path
import gzip, json, random, re, time
from tools import cross_book_pair_keys as graph

DEST=Path('results/preparation')
RATIOS=(1,2,4,8,16,32,64,128)
WRONG={'English':'Latin','Latin':'English','Arabic':'Hebrew','Hebrew':'Arabic'}
CAP=20000


def bag(w):return ''.join(sorted(w))


class Reader:
    def __init__(self,ref,kind):
        self.kind=kind;self.alpha=set(''.join(ref))
        self.edges=Counter();self.pos=Counter();self.lex=defaultdict(Counter)
        for w in ref:
            self.edges.update(zip('^'+w,w+'$'))
            self.pos.update((len(w),i,c) for i,c in enumerate(w))
            self.lex[bag(w)][w]+=1

    def strength(self,last,n,i,ch):
        if self.kind=='position':
            return 1 if ch=='$' else 2*self.pos[n,i,ch]+1
        return 2*self.edges[last,ch]+1

    @cache
    def call(self,b):
        if not b or set(b)-self.alpha:return (),'unmapped'
        if self.kind=='dictionary':
            ranked=sorted(((n,w) for w,n in self.lex.get(b,{}).items()),reverse=True)
            return tuple(ranked[:2]),'ranked' if ranked else 'unseen'
        chars=tuple(sorted(set(b)));counts=tuple(b.count(c) for c in chars);n=len(b)
        if (len(chars)+1)*prod(x+1 for x in counts)>CAP:return (),'cap'
        @cache
        def best(left,last):
            i=n-sum(left)
            if i==n:return [(self.strength(last,n,i,'$'),'')]
            candidates=[]
            for j,ch in enumerate(chars):
                if not left[j]:continue
                rest=left[:j]+(left[j]-1,)+left[j+1:]
                weight=self.strength(last,n,i,ch)
                candidates.extend((weight*s,ch+w) for s,w in best(rest,ch))
            return sorted(candidates,reverse=True)[:2]
        result=tuple(best(counts,'^'))
        best.cache_clear()
        return result,'ranked'


def choice(rank,threshold):
    if threshold is None or not rank:return None
    if len(rank)>1 and (rank[0][0]==rank[1][0] or rank[0][0]<threshold*rank[1][0]):return None
    return rank[0][1]


def calibrate(reader,words):
    grades=[]
    for ratio in RATIOS:
        right=wrong=0
        for w in words:
            ans=choice(reader.call(bag(w))[0],ratio)
            right+=ans==w;wrong+=ans is not None and ans!=w
        grades.append([ratio,right,wrong])
    valid=[r for r,c,w in grades if c+w and 10*w<=c+w]
    return (valid[0] if valid else None),grades


def oracle_checks():
    for kind in ('bigram','position'):
        reader=Reader(['abc','cab','bac','bba','aac','cc','a'],kind)
        for w in ['a','ab','aaab','ccba','abccba','bbb']:
            all_paths=[]
            for p in set(permutations(w)):
                s=''.join(p);wt=prod(reader.strength(a,len(s),i,b)
                                       for i,(a,b) in enumerate(zip('^'+s,s+'$')))
                all_paths.append((wt,s))
            assert reader.call(bag(w))[0]==tuple(sorted(all_paths,reverse=True)[:2])
    tie=Reader(['a','b'],'bigram').call('ab')[0]
    assert len(tie)==2 and choice(tie,1) is None
    assert Reader(['abcdefghijkl'],'bigram').call('abcdefghijkl')[1]=='cap'
    assert choice(((6,'ab'),(3,'ba')),2)=='ab' and choice(((6,'ab'),(3,'ba')),4) is None


def locked_key(lang,genre,ref,fit,oldheld):
    stage='genre' if genre else 'final'
    salt='graph-20261204/'+stage+'/'+lang
    old=json.loads((DEST/'cross_book_keys_all.json').read_bytes())['known'][stage+'/'+lang+'/pairs']
    obs=graph.encrypt(fit,salt);opaque=graph.alphabet(obs);plain=graph.alphabet(ref)
    loss,keys=graph.solve(graph.profile(obs,opaque,False,''),graph.profile(ref,plain,False,''),True)
    assert loss==old['loss'] and len(keys)==old['tied_keys_found']
    key={}
    for i,h in enumerate(opaque):
        vs={plain[k[i]] if k[i]<len(plain) else None for k in keys}
        key[h]=next(iter(vs)) if len(vs)==1 else None
    for group,words in [('tokens',oldheld),('types',set(oldheld)),('unseen_types',set(oldheld)-set(fit)),
                        ('unseen_tokens',[w for w in oldheld if w not in set(fit)])]:
        result=Counter()
        for w in words:
            v=[key.get(graph.seed(salt+c)) for c in w]
            result['abstain' if None in v else 'correct' if bag(v)==bag(w) else 'wrong']+=1
        assert dict(result)==old['bags'][group]
    return salt,key,old['key']


def held_layout(lang,genre):
    words=[];blocks=[]
    if genre:
        parts=re.split(r'(?m)^([0-9]+)\s*$',Path('literature/raw/FOLGER_SONNETS/sonnets.txt').read_text(encoding='utf8'))
        for num,body in zip(parts[1::2],parts[2::2]):
            if int(num)<78:continue
            ws=[w.replace("'","").replace('’','').lower() for w in re.findall(r"[a-zA-Z]+(?:['’][a-zA-Z]+)*",body)]
            words+=ws;blocks += [num]*len(ws)
        return words[:4000],blocks[:4000]
    with gzip.open(f'results/E055/v1/{lang}_DEU_tokens.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            row=json.loads(line)
            for i,t in enumerate(row['tokens']):
                if t['eligible']:
                    words.append(t['outputs'][graph.VIEWS[lang]])
                    blocks.append((row['verse_id'],i))
                if len(words)==5000:return words,blocks
    return words,blocks


def run_lengths(correct,blocks):
    sizes=Counter();n=0;prev=None
    for ok,block in zip(correct,blocks,strict=True):
        consecutive=prev is not None and (block==prev if isinstance(block,str) else
                    block[0]==prev[0] and block[1]==prev[1]+1)
        if not ok or not consecutive:
            if n:sizes[n]+=1
            n=0
        n+=int(ok);prev=block
    if n:sizes[n]+=1
    return dict(maximum=max(sizes,default=0),histogram=sizes)


def grade(words,blocks,mapped,reader,ratio,ref,fit):
    # Predict for every input before categorizing by held truth.
    records=[]
    for value in mapped:
        if value is None:rank,reason=(),'unmapped'
        elif reader is None:rank,reason=((1,value),),'ranked'
        else:rank,reason=reader.call(bag(value))
        records.append((choice(rank,1),choice(rank,ratio),reason,bool(len(rank)>1 and rank[0][0]==rank[1][0])))
    sets=defaultdict(Counter);unique=set();correct=[];before=[]
    refbags={bag(w) for w in ref}
    for w,(top,ans,reason,tie) in zip(words,records,strict=True):
        strata=['all']
        if w not in ref:strata.append('unfamiliar_reference_form')
        if bag(w) not in refbags:strata.append('unseen_reference_bag')
        if w not in fit:strata.append('unfamiliar_cipher_fit')
        correct.append(ans==w);before.append(top==w)
        for group in strata:
            for unit in (['tokens','types'] if w not in unique else ['tokens']):
                c=sets[group+'/'+unit];c['n']+=1
                for tag,res in [('top',top),('accepted',ans)]:
                    c[tag+('_correct' if res==w else '_abstain' if res is None else '_wrong')]+=1
                c['ties']+=tie
                if reason!='ranked':c[reason]+=1
        unique.add(w)
    # For no-order reader shuffled inputs differ per occurrence. The type
    # summary uses the first appearance for all methods.
    return dict(strata=sets,runs=run_lengths(correct,blocks),top_runs=run_lengths(before,blocks))


def panel(lang,genre):
    ref=graph.book(lang,'GEN');cal=graph.book(lang,'EXO')[:1000]
    fit,oldheld=graph.poetry() if genre else (graph.book(lang,'NUM'),graph.book(lang,'DEU'))
    salt,key,keygrade=locked_key(lang,genre,ref,fit,oldheld)
    shuffled=graph.encrypt(ref,'historical-order/shuffled/'+lang)
    ids={graph.seed('historical-order/shuffled/'+lang+c):c for c in set(''.join(ref))}
    wrong=graph.book(WRONG[lang],'GEN');source=graph.alphabet(wrong);target=graph.alphabet(ref)
    # Preserve excess wrong-reference letters as distinct foreign units.
    ren={c:(target[i] if i<len(target) else chr(0xe000+i)) for i,c in enumerate(source)}
    models={k:Reader(ref,k) for k in ('bigram','position','dictionary')}
    models['shuffled_reference']=Reader([''.join(ids[x] for x in w) for w in shuffled],'bigram')
    models['wrong_language']=Reader([''.join(ren[c] for c in w) for w in wrong],'bigram')
    calrows={k:calibrate(r,cal) for k,r in models.items()}
    words,blocks=held_layout(lang,genre);assert words[:4000]==oldheld
    cipher=graph.encrypt(words,salt)
    exact={graph.seed(salt+c):c for c in set(''.join(words))}
    swap=str.maketrans(target[0]+target[1],target[1]+target[0])
    mapped={}
    for name,m in [('graph',key),('oracle',exact)]:
        raw=[[m.get(h) for h in row] for row in cipher]
        mapped[name]=[''.join(v) if None not in v else None for v in raw]
    mapped['wrong_key']=[w.translate(swap) for w in mapped['oracle']]
    out={}
    for part,start,stop in [('prior_held',0,4000),('next_block',4000,5000)]:
        ws=words[start:stop];bs=blocks[start:stop]
        if not ws:continue
        collisions=defaultdict(Counter)
        for w in ws:collisions[bag(w)][w]+=1
        result=dict(n=len(ws),types=len(set(ws)),bags=len(collisions),
                    collision_bags=sum(len(c)>1 for c in collisions.values()),
                    collision_tokens=sum(c.total() for c in collisions.values() if len(c)>1),
                    oracle_modal_tokens=sum(max(c.values()) for c in collisions.values()),
                    oracle_modal_types=len(collisions),methods={})
        for source,forms in mapped.items():
            for name in (['bigram'] if source=='wrong_key' else [*models,'as_given']):
                reader=models.get(name);ratio=1 if reader is None else calrows[name][0]
                result['methods'][source+'/'+name]=grade(ws,bs,forms[start:stop],reader,ratio,set(ref),set(fit))
        out[part]=result
    for reader in models.values():reader.call.cache_clear()
    return dict(key_grade=keygrade,calibration=calrows,blocks=out)


if __name__=='__main__':
    start=time.process_time();oracle_checks()
    for lang,genre in [(l,False) for l in graph.VIEWS]+[('English',True)]:
        result=panel(lang,genre)
        path=DEST/f"order_recovery_{lang}_{'sonnets' if genre else 'scripture'}.json"
        path.write_text(json.dumps(result,separators=(',',':'),sort_keys=True)+'\n')
        print(path.name,round(time.process_time()-start,1),flush=True)
        if time.process_time()-start>600:raise SystemExit('CPU cap')

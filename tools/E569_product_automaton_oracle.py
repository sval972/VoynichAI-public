"""Independent prefix-path product reachability, with explicit collision witness."""
from collections import deque
def decide(codewords,max_states=4096):
    if not codewords or any(type(w) is not str or not w or len(w)>64 for w in codewords) or len(set(codewords))!=len(codewords):raise ValueError('Distinct nonempty bounded literal codewords required')
    words=frozenset(codewords);prefixes={''}
    for word in words:
        for n in range(1,len(word)):prefixes.add(word[:n])
    alphabet=sorted(set(''.join(words)));initial=('', '',False);queue=deque([initial]);previous={initial:None}
    def options(prefix,char):
        new=prefix+char;result=[]
        if new in words:result.append(('',True))
        if new in prefixes:result.append((new,False))
        return result
    while queue:
        state=queue.popleft();left,right,diverged=state
        for char in alphabet:
            for lp,lb in options(left,char):
                for rp,rb in options(right,char):
                    new=(lp,rp,diverged or lb!=rb)
                    if new in previous:continue
                    if len(previous)>=max_states:return dict(status='CENSORED',uniquely_decodable=None,states=len(previous),collision=None)
                    previous[new]=(state,char,lb,rb)
                    if new==('', '',True):
                        actions=[];cursor=new
                        while previous[cursor] is not None:
                            parent,letter,a,b=previous[cursor];actions.append((letter,a,b));cursor=parent
                        actions.reverse();text=''.join(a[0] for a in actions);paths=[]
                        for side in [1,2]:
                            start=0;path=[]
                            for index,action in enumerate(actions,1):
                                if action[side]:path.append(text[start:index]);start=index
                            assert start==len(text);paths.append(path)
                        assert paths[0]!=paths[1] and all(''.join(path)==text and all(w in words for w in path) for path in paths)
                        return dict(status='COMPLETE',uniquely_decodable=False,states=len(previous),collision=dict(text=text,left_codewords=paths[0],right_codewords=paths[1]))
                    queue.append(new)
    return dict(status='COMPLETE',uniquely_decodable=True,states=len(previous),collision=None)

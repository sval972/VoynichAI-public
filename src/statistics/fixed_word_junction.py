"""Exact supplied-word sequence relation, permitting explicit empty-right rules.

No dictionary inference, key recovery, probability, cascade or source repair.
The word index always advances; consumed prefixes cannot be reused as suffixes.
"""
class FixedWordJunction:
    def __init__(self,rules,alphabet):
        self.alphabet=frozenset(alphabet)
        if any(not isinstance(a,str) or len(a)!=1 for a in self.alphabet):raise ValueError('Single-unit alphabet required')
        self.rules=[dict(id='ID',u='',v='',w='')]+[dict(r) for r in rules]
        if len({r['id'] for r in self.rules})!=len(self.rules):raise ValueError('Duplicate rule ID')
        for r in self.rules[1:]:
            if not r['u'] or not r['w'] or any(not isinstance(r[k],str) for k in ('u','v','w')):raise ValueError('Nonoptional positive rule required')
            if any(c not in self.alphabet for k in ('u','v','w') for c in r[k]):raise ValueError('Unknown rule unit')

    def solve(self,words,target=None,max_states=10000,max_edges=100000):
        words=tuple(words)
        if not words or any(not isinstance(w,str) or not w or any(c not in self.alphabet for c in w) for w in words):raise ValueError('Nonempty known-unit words required')
        if target is not None and (not isinstance(target,str) or any(c not in self.alphabet for c in target)):raise ValueError('Unknown target unit')
        if any(type(n) is not int or n<0 for n in (max_states,max_edges)):raise ValueError('Nonnegative graph caps required')
        states=0;edges=0
        def censored(reason):return dict(status='CENSORED',reason=reason,count=None,states=states,edges=edges,witness=None,surface_filtered=target is not None,count_kind='LABELLED_DERIVATIONS')
        if max_states==0:return censored('STATE_CAP')
        front={('',0):(1,(),())};states=1
        for j,word in enumerate(words):
            after={};last=j==len(words)-1
            choices=[r for r in self.rules if not r['u'] or word.endswith(r['u'])]
            for (prefix,pos),(count,path,emits) in front.items():
                if not word.startswith(prefix):continue
                for r in choices:
                    if len(prefix)+len(r['u'])>len(word):continue
                    if last and r['v']:continue
                    if not last and not words[j+1].startswith(r['v']):continue
                    end=len(word)-len(r['u']) if r['u'] else len(word)
                    emission=word[len(prefix):end]+r['w']
                    newpos=pos+len(emission) if target is not None else 0
                    if target is not None and target[pos:newpos]!=emission:continue
                    if last and target is not None and newpos!=len(target):continue
                    key=(r['v'],newpos)
                    if key not in after:
                        if states>=max_states:return censored('STATE_CAP')
                        states+=1;after[key]=(0,path+(r['id'],),emits+(emission,))
                    if edges>=max_edges:return censored('EDGE_CAP')
                    edges+=1;old,first_path,first_emits=after[key];after[key]=(old+count,first_path,first_emits)
            front=after
            if not front:break
        total=sum(q[0] for q in front.values());witness=None
        if total and target is not None:
            _,path,emits=next(iter(front.values()));assert len(path)==len(words) and ''.join(emits)==target
            witness=dict(rule_ids=list(path),emissions=list(emits),output=''.join(emits),returned_witnesses=1,total_may_be_larger=True)
        return dict(status='EXACT',reason=None,count=str(total),states=states,edges=edges,witness=witness,surface_filtered=target is not None,count_kind='LABELLED_DERIVATIONS')

def rotate_first_sound(target,sound_order):
    if len(set(sound_order))!=len(sound_order) or len(sound_order)<2:raise ValueError('Unique sound order required')
    for i,c in enumerate(target):
        if c in sound_order:
            replacement=sound_order[(sound_order.index(c)+1)%len(sound_order)]
            return dict(status='DEFINED',position=i,original=c,replacement=replacement,target=target[:i]+replacement+target[i+1:])
    return dict(status='NOT_DEFINED',position=None,original=None,replacement=None,target=None)

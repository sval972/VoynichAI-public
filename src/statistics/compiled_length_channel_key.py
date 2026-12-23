"""Key-dependent exact supplied-length slices; no inferred stopping rule."""
from fractions import Fraction as F
from src.statistics.compiled_channel_key import CompiledChannelKey

class CompiledLengthChannelKey(CompiledChannelKey):
    def __init__(self,book,start,transition,rate,streams,lengths,trigrams=None):
        super().__init__(book,start,transition,rate,streams,trigrams)
        if not isinstance(lengths,(tuple,list)) or len(lengths)!=len(self.compiled) or any(type(L)is not int or L<0 for L in lengths):
            raise ValueError('one literal nonnegative supplied length per message')
        self._lengths=tuple(lengths)
        self.length_nodes=[]
        for c,target in zip(self.compiled,self._lengths):
            n=c['n'];reach=[set() for _ in range(n+1)];reach[0].add(('',0))
            for i in range(n):
                for h,L in reach[i]:
                    for edge in c['nodes'][i].get(h,()):
                        end,plain,indices,ch,last,feature=edge
                        if L+len(plain)<=target:reach[end].add((last,L+len(plain)))
            live=[set() for _ in range(n+1)];live[n]={s for s in reach[n] if s[1]==target};nodes=[{} for _ in range(n+1)]
            for i in range(n-1,-1,-1):
                for h,L in sorted(reach[i]):
                    choices=[e for e in c['nodes'][i].get(h,()) if (e[4],L+len(e[1])) in live[e[0]]]
                    if choices:nodes[i][h,L]=choices;live[i].add((h,L))
            self.length_nodes.append(nodes)
        self.length_state_counts=tuple(sum(len(z) for z in nodes) for nodes in self.length_nodes)

    @property
    def lengths(self):return self._lengths

    def evaluate(self,key,cache=True):
        key=self.key(key)
        if key in self._cache:return self._cache[key]
        factors=self.factors(key);records=[];joint_mass=joint_best=F(1);joint_paths=1
        for c,target,nodes in zip(self.compiled,self._lengths,self.length_nodes):
            n=c['n'];dp=[{} for _ in range(n+1)];dp[0]['',0]=(1,F(1),F(1),1,'','')
            for i in range(n):
                for (h,L),(count,mass,best,k,lo,hi) in dp[i].items():
                    for end,plain,indices,ch,last,feature in nodes[i].get((h,L),()):
                        f=factors[feature]*ch;state=(last,L+len(plain));nc,nm,nb,nk,nlo,nhi=dp[end].get(state,(0,F(0),None,0,None,None));score=best*f;text=''.join(self.alphabet[key[v]] for v in indices);low=lo+text;high=hi+text
                        if nb is None or score>nb:nb=score;nk=k;nlo=low;nhi=high
                        elif score==nb:nk+=k;nlo=min(nlo,low);nhi=max(nhi,high)
                        dp[end][state]=(nc+count,nm+mass*f,nb,nk,nlo,nhi)
            terminal=[v for (h,L),v in dp[n].items() if L==target];count=sum(v[0] for v in terminal);total=sum((v[1] for v in terminal),F(0));best=max((v[2] for v in terminal),default=None);winners=[v for v in terminal if v[2]==best];bc=sum(v[3] for v in winners);lo=min((v[4] for v in winners),default=None);hi=max((v[5] for v in winners),default=None);selected=self.target_mass(c,lo,key,factors) if count else F(0)
            assert not count or len(lo)==target and best<=selected<=total
            r=dict(plaintext_length=target,tokens=c['tokens'],paths=count,total_weight=total,best_path_weight=best,best_paths=bc,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/total if count else None,score_scope='compiled key-dependent supplied-length ideal channel score; not inferred length, finite-deck likelihood or aggregated plaintext optimum')
            records.append(r);joint_mass*=total;joint_best*=best if count else 0;joint_paths*=count
        result=dict(key=list(key),records=records,total_mass=joint_mass,best_path_product=joint_best,joint_paths=joint_paths)
        if cache:self._cache[key]=result
        return result

import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
from sp_cover import saved
idx={};pins={}
def load(k):
    b=saved('reports/'+k+'.json')
    pins[k]=hashlib.sha256(b).hexdigest()
    return json.loads(b)
def init(i,n,unit,plant,scope='full decision',design='paired invented draws on one fixed layout per edition'):
    global k
    k=i
    idx[i]=dict(n_per_law=n,independent_new_works=0,unit=unit,strength=plant,scope=scope,design=design,laws={})
def add(tag,t,expected=None):
    if expected is not None:assert t==expected,(k,tag,t)
    n=idx[k]['n_per_law']
    z=dict(zip(['IT','ZL','paired'] if len(t)>1 else ['one_comparison'],t))
    a=dict(counts=z,Wilson={v:wilson(x,n) for v,x in z.items()})
    if len(t)>1:
        x,y=t[:2];lo=max(x+y-n,0);hi=min(x,y)
        if len(t)==3:assert lo<=t[2]<=hi
        a.update(joint_count_limits=[lo,hi],independence_count=x*y/n)
    idx[k]['laws'][tag]=a
def both(t):return [t['IT'],t['ZL'],t.get('joint',t.get('both'))]
def main():
    init(2424,100,'eligible ending choices','sample from doubled rule q vs equal-vote p','fixed forecast and rivals, complete screen','separate editions, independent draws or shared per base/fold')
    H=[load('ending_transfer/sim_'+w)['summary'] for w in W]
    for j,c in dict(p_single=[0,0],p_shared=[1,1],q_single=[15,4],q_shared=[5,3]).items():
        assert all(len(u[j]['draws'])==100 for u in H)
        add(j,[sum(t['passed'] for t in u[j]['draws']) for u in H],c)
    init(2425,20,'one-row ahead history','.80/.20 cue','forecast with layout and disruption controls')
    for j,v in load('ahead/calibration').items():add(j,both(v['calls']),dict(planted=[20]*3,null=[0]*3,position=[0,1,0],style=[1]*3)[j])
    init(2426,20,'fixed single and double inventories','.90 and .60 rank order','single assignments, fitting and order decision')
    for j,v in load('solo/calibration').items():
        if j!='calibrated':add(j,both(v['primary']),dict(fair=[1,1,0],sheet=[1]*3,single=[2,2,1],strong=[20]*3,weak=[12,9,7])[j])
    init(2427,100,'IT exposure graph','.70 copying else fair, .10 doubtful','conditional second-edition screen','one linked response per site, no paired replication')
    for j,v in load('rc/calibration').items():add(j,[v['calls']],[100 if j=='transfer' else 0])
    init(2428,20,'width and ending masks','.65 vs .10 private','simulated inventories, reference search and screen')
    for j,v in load('unspaced_end/calibration').items():add(j,v['calls'],dict(cluster=[1]*3,flat=[1,1,0],plant=[20]*3)[j])
    init(2429,200,'known ordinary roles','ordinary interior vs true edge','reference models on actual ordinary material, panel decision only','resampled panels with replacement, no independent works or across-view joint draws assumed')
    a,b=[load('drawing_edge/control_'+w) for w in W]
    for side in ('start','end'):
        for i,ref in enumerate(['interior','edge']):
            for tag in ('correct','wrong'):
                add(side+' '+ref+' '+tag,[z['counts'][side][i][tag] for z in (a,b)])
    for j in a['profiles']:
        for tag in ('correct','wrong'):add(j+' '+tag,[z['profiles'][j][tag] for z in (a,b)])
    assert idx[2429]['laws']['start interior wrong']['counts']==dict(IT=0,ZL=1)
    init(2430,40,'role and length counts','G .10/.10/.65/.15, .20 sheet mixture','complete profile fit and swap screen')
    for j,z in enumerate(load('after_profile/calibration')['summary']):
        add(['edge','interior','half','parity','distinct'][j],[v['hits'][0] for v in both(z)],[[1,1,0],[1,1,0],[0]*3,[0]*3,[39,31,31]][j])
    for i,j,n,names,vals in [(2431,'A',40,['rank','rankSheet','plant','heading'],[[0,2,0],[0,1,0],[40,39,39],[40,39,39]]),(2432,'B',20,['null','plant','proxy'],[[1,0,0],[20]*3,[0]*3])]:
        if j=='A':init(i,n,'rank-matched slots','+.35 first-line increase','matched contrast and flips, heading is equivalent')
        else:init(i,n,'known-outcome layout','±2 log odds','initial and outcome simulation with refits')
        J=both(load('marked_openings/gate'+j)['counts'])
        for t,name in enumerate(names):add(name,[u[t][0] for u in J],vals[t])
    for i,j,n,names,vals in [(2433,'A',40,['null','copy','plant'],[[1,0,0],[0]*3,[40,39,39]]),(2434,'B',20,['null','shortening','plant'],[[0]*3,[0]*3,[20,14,14]])]:
        if j=='A':init(i,n,'opening and frame memberships','+.45 first-line increase','matched decision and flips')
        else:init(i,n,'observed outcomes and opportunities','.65/.025 + sheet shift','new predictor only, fit and disruption')
        J=both(load('recurring/gate'+j)['values'])
        for t,name in enumerate(names):add(name,[u[t]['k'] for u in J],vals[t])
    for j,i,unit,plant,v in [('A',2435,'real widths','half nearest replacements',dict(null=[0]*3,plant=[20]*3,template=[20]*3)),
       ('B',2436,'fixed row and ordinal masks','3/5 switch .25',dict(null=[0,4,0],plant=[20,19,19],drift=[18,16,14],alternating=[0]*3,fixed=[0]*3)),
       ('C',2437,'runs with two invented cores','state switch .25',dict(null=[0,1,0],plant=[19,16,15],drift=[13,12,8]))]:
        init(i,20,unit,plant,'fixed masks and complete decision, no fitted law')
        for tag,r in load('ordered/gate'+j)['cal'].items():add(tag,[x[0] for x in both(r)],v[tag])
    for j,i,n,v in [('A',2438,40,dict(null=[0]*3,plant=[40]*3)),('B',2439,100,dict(null=[2,2,0],plant=[100]*3,drift=[5,5,2]))]:
        if i==2438:init(i,n,'offer graph','.85 orientation cue','cue and disruption screen, no fitted word forecast')
        else:init(i,n,'actual side counts','.35 common private draw','page generation, full link comparison')
        for tag,r in load('leaves/gate'+j)['summary'].items():add(tag,[x['k'] for x in both(r)],v[tag])
    init(2440,0,'fixed class margins','weight 9^matches','exact conditional decision','no sampled books')
    x=load('leaves/booksC');y=load('leaves/gateC')
    for tag in ('null','plant'):
        t=[F(x[w][tag]) for w in W];lim=[max(F(),sum(t)-1),min(t)]
        assert lim==list(map(F,y[tag]))
        assert [round(float(v),5) for v in t]==dict(null=[.01505,.01503],plant=[.99904,.99786])[tag]
        idx[k]['laws'][tag]=dict(exact=list(map(str,t)),joint_bounds=list(map(str,lim)))
    assert list(idx)==list(range(2424,2441))
    print(len(idx),sum(len(x['laws']) for x in idx.values()))
    put('index',dict(studies=idx,source_sha256=pins))
def dependence():
    for a,b in itertools.product(range(7),repeat=2):
        z={len(set(range(a))&set(t)) for t in itertools.combinations(range(6),b)}
        assert z==set(range(max(0,a+b-6),min(a,b)+1))
    # A latent template independently sets two margins. Select complete cases by agreement.
    R=list(itertools.product(range(2),repeat=2))
    assert mean(i==j for i,j in R)==.5
    assert mean(i==j for i,j in R if i==j)==1
    for u in (1,2,5):
        assert sum(i<u and j<u for i,j in itertools.product(range(6),repeat=2))==u*u
        assert sum(i<u and i<u for i in range(6))==u
if __name__=='__main__':
    safe();dependence();main()

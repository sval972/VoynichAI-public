"""Matched generated histories at the geometry-only opportunity sizes."""
from collections import defaultdict,Counter
import json
from pathlib import Path
import numpy as np
from math import sin, cos, pi, sqrt

def critical(df):
    # Invert Student CDF using its cos(theta)^(df-1) density, theta=atan(t/sqrt(df)).
    def integral(theta):
        v=[theta,sin(theta)]
        for k in range(2,df):
            v.append(sin(theta)*cos(theta)**(k-1)/k+(k-1)*v[k-2]/k)
        return v[df-1]
    lo,hi=0.,pi/2
    target=.9*integral(hi)
    for _ in range(60):
        mid=(lo+hi)/2
        if integral(mid)<target:lo=mid
        else:hi=mid
    return sqrt(df)*sin(hi)/cos(hi)


OUT=Path("results/preparation/gallows_layout_only")
R=1000

def clustered_sizes(pages,section):
    clusters=defaultdict(lambda:np.zeros(3,dtype=int))
    for row in pages.values():
        if row["section"]!=section:continue
        for w in row["windows"]:
            eligible=(w["evidence"]=="red" if section=="S" else w["evidence"] in ("top","gap"))
            if eligible and w["three"] and min(w["map_mass"])>0:
                clusters[tuple(row["sheet"])]+=w["map_mass"]
    return np.array([clusters[s] for s in sorted(clusters)])

def interval(values):
    with np.errstate(invalid="ignore",divide="ignore"):
        mean=values.mean(axis=1)
        radius=critical(values.shape[1]-1)*values.std(axis=1,ddof=1)/np.sqrt(values.shape[1])
    return mean-radius,mean+radius

def pooled_interval(nums,dens,contrast,log_ratio=False):
    # Leave each physical sheet out of the same paired contrast. Allows zero cells on individual sheets.
    def statistic(x,y):
        with np.errstate(invalid="ignore",divide="ignore"):
            v=x/y
            return np.log(v[...,0]/v[...,2]) if log_ratio else v[...,contrast]-v[...,2]
    a,b=nums.sum(axis=1),dens.sum(axis=1)
    center=statistic(a,b)
    omission=statistic(a[:,None]-nums,b[:,None]-dens)
    S=nums.shape[1]
    rad=critical(S-1)*np.sqrt((S-1)/S*((omission-omission.mean(axis=1,keepdims=True))**2).sum(axis=1))
    return center-rad,center+rad


def experiment(n,delta,history,seed):
    rng=np.random.default_rng(seed)
    scale=rng.uniform(.8,1.2,(R,len(n),1))
    gain=np.array([1.5,1,1]) if history=="shift" else np.ones(3)
    p1=.06*scale*gain
    p2=.04*scale*gain
    first=rng.binomial(n,p1)
    second=rng.binomial(n-first,p2/(1-p1))
    probs=np.array([.1+delta,.1+(delta/2 if history=="gradual" else 0),.1])
    calls={}
    for mask in ("clear","uncertain"):
        conserved,returned,persistent,opened,finite=[np.ones(R,dtype=bool) for _ in range(5)]
        for j,size in enumerate((first,second)):
            # Identical hidden underlying values for both visibility analyses.
            draw=np.random.default_rng(seed+11+j)
            elevated=draw.binomial(size,probs)
            missing_hi=draw.binomial(elevated,.05) if mask=="uncertain" else 0
            missing_lo=draw.binomial(size-elevated,.05) if mask=="uncertain" else 0
            with np.errstate(divide="ignore",invalid="ignore"):
                lower=(elevated-missing_hi)/size
                upper=(elevated+missing_lo)/size
                rho=np.log((size[:,:,0]/n[:,0])/(size[:,:,2]/n[:,2]))
            rl,rh=interval(rho)
            ll,_=interval(lower[:,:,1]-upper[:,:,2])
            _,hh=interval(upper[:,:,1]-lower[:,:,2])
            ol,_=interval(lower[:,:,0]-upper[:,:,2])
            finite &= np.isfinite(rl+rh+ll+hh+ol)
            conserved &= (rl>=np.log(.8)) & (rh<=np.log(1.25))
            returned &= (ll>=-.05) & (hh<=.05)
            persistent &= ll>.05
            opened &= ol>0
        calls[mask]=dict(evaluable=int(finite.sum()),conservation=int((conserved&finite).sum()),
            line2_equivalent=int((returned&finite).sum()),line2_persistent=int((persistent&finite).sum()),
            step=int((finite&conserved&opened&returned).sum()))
    pc,pe,pp,po=[np.ones(R,dtype=bool) for _ in range(4)]
    for j,size in enumerate((first,second)):
        elevated=np.random.default_rng(seed+11+j).binomial(size,probs)
        rl,rh=pooled_interval(size,np.broadcast_to(n,size.shape),0,True)
        ll,hh=pooled_interval(elevated,size,1)
        ol,_=pooled_interval(elevated,size,0)
        pc &= (rl>=np.log(.8)) & (rh<=np.log(1.25))
        pe &= (ll>=-.05) & (hh<=.05)
        pp &= ll>.05
        po &= ol>0
    calls["pooled_clear_sensitivity"]=dict(conservation=int(pc.sum()),line2_equivalent=int(pe.sum()),
        line2_persistent=int(pp.sum()),step=int((pc&pe&po).sum()))
    return calls

def history_fixture():
    # Binary pairs are synthetic categories; both rows give a fixed string of observed IDs.
    underlying=[[1,2,1,2,0],[2,1,0,1],[0,2,1,2]]
    typography=[[({1:3,2:4}.get(k,k) if i==0 else k) for k in row] for i,row in enumerate(underlying)]
    heading_words=[[3,4,3,4,0],[2,1,0,1],[0,2,1,2]]
    assert typography==heading_words and underlying[0]!=heading_words[0]
    assert abs(critical(4)-2.131846786)<1e-8 and abs(critical(20)-1.724718243)<1e-8
    return dict(underlying=underlying,heading=heading_words,rendered=typography)


def main():
    pages=json.loads((OUT/"geometry.json").read_bytes())
    out={"identical_history_fixture":history_fixture()}
    for section in ("S","H"):
        n=clustered_sizes(pages,section)
        results={}
        for i,d in enumerate((.1,.25,.45)):
            panels={h:experiment(n,d,h,240103+i*100) for h in ("step","shift","gradual")}
            # Same observations from a heading vocabulary with distinct characters.
            panels["meaningful_heading"]=experiment(n,d,"heading",240103+i*100)
            assert panels["meaningful_heading"]==panels["step"]
            results[str(d)]=panels
            print(section,d,{h:(s["clear"]["step"],s["clear"]["line2_equivalent"],s["clear"]["line2_persistent"]) for h,s in panels.items()})
        out[section]=dict(replicates=R,clusters=len(n),sizes=n.tolist(),results=results)
    (OUT/"controls.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()

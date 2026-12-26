"""Oponentův vlastní program: jiný výpočet S a jiné umělé světy. Z ostrých dat bere jen masku úplnosti a skupiny
a roční výkyvy UVNITŘ období. Skutečné minulé a příští tempo nikdy nespojí."""
import sys, json, itertools, pathlib, collections
import numpy as np
K=pathlib.Path(__file__).resolve().parents[2]/'kod'; sys.path.insert(0,str(K))
import jadro as j, ostry as o, zkouska as z, data as d
Z=json.loads((o.VYS/'zamek.json').read_text()); w,k,zz=Z['vahy'],Z['nasobek_chyby'],Z['Z']
SKUT=[s for s,_ in z.hlavni_sady()]; N=int(sys.argv[1])
rng=np.random.default_rng(777)
G=sorted(set(SKUT[0].skupiny)|set(SKUT[1].skupiny))

def moje_S(s, hr):                      # kovariance po dvojicích zemí maticově, jiná cesta než jadro.slozky
    i=[s.roky.index(h) for h in hr]; X=s.L[i]; T=100*np.diff(X,axis=0)/np.diff(hr)[:,None,None]
    T=T-np.nanmean(T,axis=2)[:,:,None]; num=np.zeros(X.shape[2]); den=num.copy(); m=~np.isnan(X[0]); n=np.zeros(X.shape[2])
    for a,b in itertools.permutations(range(X.shape[1]),2):
        q=m[a]&m[b]; n+=q
        for p in range(len(T)-1):
            num[q]+=(T[p,a]*T[p+1,b])[q]; den[q]+=(T[p,a]*T[p,b])[q]
    return num/n,den/n

def autokov(s,maxh=8):
    ven=[]
    for a,b in zip(s.hranice,s.hranice[1:]):
        g,n=j.rocni_vykyvy(s,a,b,min(maxh,b-a-1)); ven.append((a,b,(g/g[0]).round(2).tolist(),round(g[0]**.5,2)))
    return ven

def tail(size,df): 
    return rng.standard_t(df,size=size)/np.sqrt(df/(df-2)) if df else rng.normal(size=size)

def svet(S, podil_sk=.5, df=None, otres=((1.1,.35,0),(0,0,0)), sd=(1.55,.73), vlastni=(1.4,.81), S_sk=None, sluzby=0.):
    """S = podíl tempa, který přejde dál. otres = (roční výkyv, ar1, ar2) společný všem zemím; vlastni = tempo dané země"""
    sdil=[dict(zip(G,tail(len(G),df))) for _ in range(4)]; ven=[]
    SG=dict(zip(G,S_sk(rng,len(G)))) if S_sk else None
    for q,s in enumerate(SKUT):
        R,C,I=s.L.shape; h=[s.roky.index(x) for x in s.hranice]; sl=np.isin(s.polozky,d.SLUZBY)*1.
        nov=lambda p: sd[q]*(np.sqrt(podil_sk)*np.array([sdil[p+q][g] for g in s.skupiny])+np.sqrt(1-podil_sk)*tail(I,df))
        r=np.array([SG[g] for g in s.skupiny]) if SG else S
        x=nov(0); tempo=np.empty((R-1,I)); vl=np.empty((R-1,C,I))
        trv=rng.normal(size=(C,I))*vlastni[q]*.7      # trvalé tempo jedné země: nesmí S ovlivnit
        for p,(a,b) in enumerate(zip(h,h[1:])):
            if p: x=r*x+np.sqrt(np.maximum(1-r*r,0))*nov(p)
            tempo[a:b]=x+sluzby*sl; vl[a:b]=trv+rng.normal(size=(C,I))*vlastni[q]*.7
        so,f1,f2=otres[q]; e=rng.normal(size=(R+40,I)); u=np.zeros((R+40,I))
        for t in range(2,R+40): u[t]=f1*u[t-1]+f2*u[t-2]+e[t]
        g0=(1-f2)/((1+f2)*((1-f2)**2-f1**2)); u=u[41:]*so/np.sqrt(g0)
        L=np.zeros((R,C,I)); L[1:]=np.cumsum((tempo+u)[:,None]+vl+rng.normal(size=(R-1,C,I))*2,0)/100
        L[:,np.isnan(s.L[0])]=np.nan; ven.append(s._replace(L=L))
    return ven

def zkus(jm,**kw):
    r=[];cit=np.zeros(2);jme=np.zeros(2);kody=collections.Counter();duv=collections.Counter();proti=0;dov=collections.Counter()
    for _ in range(N):
        x=svet(**kw); a=j.odhad(x,w); v=j.zaver(a,k,zz,j.odhad(x,w,tri=True),j.odhad(x,w,konec=2019))
        for i,s in enumerate(x):
            c,q=j.slozky(*(lambda T:(T[:-1],T[1:]))(j.tempa(s.L,s.roky,j.obdobi(s.hranice)))); cit[i]+=c.sum(); jme[i]+=q.sum()
        kody[v['kod']]+=1; duv.update(v['duvody']); r.append((a['S'],*v['interval'],v['padlo_stale_tempo'],v['padlo_stridani'],a['chyba'],*a['S_sad'],*a['chyba_sad']))
        if v['kod']=='většina vydržela':
            pr=[o.predpoved(s) for s in x]; proti+=any(p['naskok_trva']>p['zastavi_se'] for p in pr)
    r=np.array(r,float); cil=cit/jme; T=float(np.dot(w,cil))
    print(jm,json.dumps({"cíl sad":cil.round(2).tolist(),"cíl":round(T,3),"průměr":r[:,0].mean().round(3),"chyba":r[:,0].std().round(3),"hlášená":r[:,5].mean().round(3),
      "pokrytí":((r[:,1]<=T)&(T<=r[:,2])).mean().round(3),"pokrytí sad":[((r[:,6+i]-k*r[:,8+i]<=cil[i])&(cil[i]<=r[:,6+i]+k*r[:,8+i])).mean().round(3) for i in (0,1)],
      "nad .5":(r[:,1]>.5).mean().round(3),"pod .5":(r[:,2]<.5).mean().round(3),"padla 0":r[:,4].mean().round(3),"padlo Z":r[:,3].mean().round(3),
      "věty":{a:round(b/N,3) for a,b in kody.most_common()},"důvody":{a:round(b/N,3) for a,b in duv.items()},"předpověď proti větě aspoň v 1 sadě":round(proti/max(kody['většina vydržela'],1),2)},ensure_ascii=False,default=float),flush=True)
    return r

if __name__=="__main__":
    x=svet(.6,df=4)
    for konec in (None,2019):
        for q in (0,1):
            h=list(x[q].hranice); h[-1]=konec or h[-1]; c,v=moje_S(x[q],h)
            a=j.odhad(x,w,konec=konec); assert abs(c.sum()/v.sum()-a['S_sad'][q])<1e-10
    cv=[moje_S(s,s.hranice) for s in x]; J=[]
    for g in G: J.append(sum(ww*c[s.skupiny!=g].sum()/v[s.skupiny!=g].sum() for ww,(c,v),s in zip(np.array(w)/sum(w),cv,x)))
    J=np.array(J); assert abs(np.sqrt(14/15*((J-J.mean())**2).sum())-j.odhad(x,w)['chyba'])<1e-10; print("vlastní výpočet S i chyby: shoda pod 1e-10")
    for q in (0,1): print("společné roční výkyvy uvnitř období, závislost podle odstupu let:",autokov(SKUT[q]))
    klid=((0,0,0),(0,0,0))
    for S in (0,.25,.5,.75,1): zkus(f"A klidný S={S}",S=S,otres=klid)
    for S in (0,.5,1): zkus(f"B těžké konce+silné skupiny S={S}",S=S,otres=klid,df=3,podil_sk=.8)
    zkus("C půl skupin drží, půl ne",S=0,S_sk=lambda r,n:(r.permutation(n)<n/2)*1.,otres=klid)
    zkus("D S=0, ale služby trvale +2 %",S=0,otres=klid,sluzby=2.)
    zkus("D2 S=0, služby trvale +1 %",S=0,otres=klid,sluzby=1.)

import sys; sys.argv=[sys.argv[0],sys.argv[1]]
exec(open(__file__.replace('latka_op','svety_op')).read().split('if __name__')[0])
def ar2(g,n):
    i=np.arange(n);M=np.eye(n)-1/n;best=(9e9,)
    for f1 in np.arange(-.6,.91,.05):
        for f2 in np.arange(-.7,.31,.05):
            if abs(f2)>=1 or f1+f2>=.98 or f2-f1>=.98: continue
            r=np.ones(n);r[1]=f1/(1-f2)
            for t in range(2,n): r[t]=f1*r[t-1]+f2*r[t-2]
            E=M@r[np.abs(i[:,None]-i[None])]@M; e=np.array([np.trace(E,h)/n for h in range(len(g))]); v=max(e@g/(e@e),0); c=((g-v*e)**2).sum()
            if c<best[0]: best=(c,v,round(f1,2),round(f2,2),r)
    return best
def Z2(s,vyn=None,druh=2):
    s2=s if vyn is None else s._replace(L=s.L[:,:,s.skupiny!=vyn],polozky=[p for p,g in zip(s.polozky,s.skupiny) if g!=vyn],skupiny=s.skupiny[s.skupiny!=vyn])
    if druh==1: return j.latka(s2)['Z_bez_meze'],None
    P=j.tempa(s2.L,s2.roky,j.obdobi(s2.hranice))[:-1];vc=ru=0;pop=[];dl=np.diff(s2.hranice)
    for p in range(len(P)):
        g,n=j.rocni_vykyvy(s2,s2.hranice[p],s2.hranice[p+1]);c,v,f1,f2,_=ar2(g,n)
        r=np.ones(80);r[1]=f1/(1-f2)
        for t in range(2,80): r[t]=f1*r[t-1]+f2*r[t-2]
        a=np.arange(n);b=np.arange(n,n+dl[p+1]);m=lambda x,y:r[np.abs(x[:,None]-y[None])].mean()
        sp=j.slozky(P[p:p+1],P[p:p+1])[1].mean();vc+=sp;ru+=v*(m(a,a)-m(a,b));pop.append((round(v**.5,2),f1,f2,round(sp,2),round(v*m(a,a),2)))
    return 1-ru/vc,pop
Za=[]
for q,s in enumerate(SKUT):
    for druh in (1,2):
        z0,pop=Z2(s,None,druh); jk=np.array([Z2(s,g,druh)[0] for g in sorted(set(s.skupiny))]);m=len(jk)
        print(("spotř.","výrob.")[q],"model AR",druh,"laťka",round(z0,3),"± (vynecháváním skupin)",round(float(np.sqrt((m-1)/m*((jk-jk.mean())**2).sum())),2),"rozmezí",jk.min().round(2),jk.max().round(2),pop)
        Za.append((z0,pop))
print("dohromady AR2:",round(w[0]*Za[1][0]+w[1]*max(Za[3][0],0),3))
# dokonale stálé tempo + společné roční výkyvy: co program řekne
st1=dict(S=1,sd=(1.48,.05),otres=((1.2,.33,0),(2.63,.09,0)),vlastni=(1.35,.5))
p1,p2=Za[1][1],Za[3][1]
sd2=(float(np.sqrt(np.mean([x[3]-x[4] for x in p1]))),float(np.sqrt(max(p2[0][3]-p2[0][4],.0025))))
st2=dict(S=1,sd=sd2,otres=((np.mean([x[0] for x in p1]),np.mean([x[1] for x in p1]),np.mean([x[2] for x in p1])),p2[0][:3]),vlastni=(1.35,.5))
zkus("E stálé tempo, výkyvy podle autorova modelu",**st1)
print(sd2); zkus("E2 stálé tempo, výkyvy s obratem po 2 letech",**st2)
st3=st2|dict(S=.5); zkus("E3 půl tempa + výkyvy s obratem",**st3); zkus("E4 žádné trvání + výkyvy s obratem",**(st2|dict(S=0)))
st4=st1|dict(S=0); zkus("E5 žádné trvání + výkyvy podle autora",**st4)
# předpověď proti větě, po sadách, S=0,75 a 1, vlastní rozptyl země podle skutečnosti
for S in (.75,1):
    n=np.zeros(3)
    for _ in range(N):
        x=svet(S,otres=((0,0,0),(0,0,0)),vlastni=(1.4,.5)); a=j.odhad(x,w)
        if a['S']-k*a['chyba']>.5:
            n[0]+=1
            for i,s in enumerate(x): pr=o.predpoved(s); n[1+i]+=pr['naskok_trva']>pr['zastavi_se']
    print("S",S,"celé nad 0,5:",int(n[0]),"předpověď 'trvá' horší než 'zastaví se': spotř.",round(n[1]/n[0],2),"výrob.",round(n[2]/n[0],2))

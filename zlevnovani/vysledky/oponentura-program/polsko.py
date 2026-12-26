import sys; sys.argv=[sys.argv[0],'300']
exec(open(__file__.replace('polsko','svety_op')).read().split('if __name__')[0])
D,zn=d.eurostat("prc_hicp_aind"); D=d.spotrebitel(D); L,ze,po=d.kostka(D,d.ROKY["spotrebitel"])
z2=zn.loc[D.index].set_index(D.set_index(["geo","polozka"]).index)
mk=np.array([[ (g,p) in z2.index and any(str(z2.loc[(g,p),h]) in("b","d","bd") for h in (1996,2005)) for p in po] for g in ze])&~np.isnan(L[0]); print("řad se značkou",mk.sum())
for chyba in (.1,.3):
    r=[]
    for _ in range(300):
        x=svet(.5,otres=((0,0,0),(0,0,0))); a=j.odhad(x,w)['S']; L2=x[0].L.copy(); L2[0]+=mk*rng.normal(size=mk.shape)*chyba
        r.append(j.odhad([x[0]._replace(L=L2),x[1]],w)['S']-a)
    print(f"náhodná chyba {chyba*100:.0f} % v cenách 1996 u označených řad: posun S průměr {np.mean(r):.3f}, směr. odch. {np.std(r):.3f}, největší {np.abs(r).max():.3f}")

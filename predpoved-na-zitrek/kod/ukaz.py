import json,sys
d=json.load(open(sys.argv[1])); vyb=sys.argv[2:] 
for st,v in d.items():
    if vyb and st not in vyb: continue
    print("##",st)
    for o in v["cista"]:
        a=v["cista"][o]; b=v["barva"][o]
        print(f" {o:3s} {a[0]}/{b[0]}/{v['tes'][o][0]} {','.join(a[1])} | {a[3]}" + ("" if a[0]==b[0] else f"\n        B: {b[3]}"))

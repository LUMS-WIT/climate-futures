import json, numpy as np
E=json.load(open("province_eta_5yr.json")); Rn=json.load(open("rain_irrigated_weighted.json"))
Y=["2002","2004","2010","2015","2018"]
print("== Province-level ETa vs wet baseline (mean of 2010 & 2015) ==")
res={}
for n in("Punjab","Sindh"):
    tot={y:E[n][y]["annual_total"] for y in Y}; kh={y:E[n][y]["kharif"] for y in Y}; rb={y:E[n][y]["rabi"] for y in Y}
    bt=(tot["2010"]+tot["2015"])/2; bk=(kh["2010"]+kh["2015"])/2; br=(rb["2010"]+rb["2015"])/2
    print(f"\n{n}: wet-baseline annual {bt:.1f} mm | Kharif mean {bk:.1f} | Rabi mean {br:.1f}")
    for y in("2002","2004","2018"):
        print(f"  {y}: annual {100*(tot[y]/bt-1):+5.1f}% ({tot[y]-bt:+6.1f} mm) | Kharif {100*(kh[y]/bk-1):+5.1f}% | Rabi {100*(rb[y]/br-1):+5.1f}%")
    x=np.array([Rn[n][y] for y in Y]); yv=np.array([tot[y] for y in Y])
    sl,ic=np.polyfit(x,yv,1); r=np.corrcoef(x,yv)[0,1]
    print(f"  Annual ETa vs rainfall (n=5): slope {sl:.3f} mm ETa per mm rain, r={r:.2f}, R2={r*r:.2f}")
    xk=np.array([Rn[n][y] for y in Y]); yk=np.array([kh[y] for y in Y]); sk=np.polyfit(xk,yk,1)[0]; rk=np.corrcoef(xk,yk)[0,1]
    print(f"  Kharif ETa vs rainfall: r={rk:.2f}")
    res[n]=dict(slope=sl,r=r)

import json, numpy as np
E=json.load(open("province_eta_7yr.json"))
W={"Punjab":{2010:30.89,2014:35.52,2015:33.16,2018:28.45,2017:36.96},"Sindh":{2010:22.70,2014:33.20,2015:32.88,2018:29.43,2017:34.06}}  # Kharif withdrawals MAF, water year Y-(Y+1), Table 1.17
Ys=[2010,2014,2015,2018]
for n in W:
    print("\n",n)
    for y in Ys: print(f"  Kharif {y}: withdrawal {W[n][y]:5.2f} MAF   Kharif ETa total {E[n][str(y)]['kharif_total']:6.1f} mm")
    base_w=np.mean([W[n][2014],W[n][2015]]); base_e=np.mean([E[n]['2014']['kharif_total'],E[n]['2015']['kharif_total']])
    dw=100*(W[n][2018]/base_w-1); de=100*(E[n]['2018']['kharif_total']/base_e-1)
    print(f"  2018 vs mean(2014,2015): withdrawal {dw:+.1f}%  ETa {de:+.1f}%  -> ETa change per 1% canal change = {de/dw:.2f}")
    x=np.array([W[n][y] for y in Ys]); e=np.array([E[n][str(y)]['kharif_total'] for y in Ys])
    sl=np.polyfit(x,e,1)[0]; r=np.corrcoef(x,e)[0,1]
    print(f"  4-pt fit: {sl:.2f} mm ETa per MAF, r={r:.2f}")

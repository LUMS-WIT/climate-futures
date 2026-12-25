import numpy as np, rasterio, glob, json
from rasterio.warp import reproject, Resampling
from rasterio.windows import from_bounds
UP="/mnt/user-data/uploads/"
POP=UP+"08146905-pak_ppp_2020_UNadj_constrained.tif"
with rasterio.open(glob.glob(UP+"*MOD_CMRSET_ETa_IBIS_2015_07.tif")[0]) as e: T=e.transform; shape=e.shape; crs=e.crs
dst=np.zeros(shape,np.float64)
with rasterio.open(POP) as s:
    reproject(rasterio.band(s,1),dst,src_transform=s.transform,src_crs=s.crs,src_nodata=-99999.0,
              dst_transform=T,dst_crs=crs,dst_nodata=0.0,resampling=Resampling.sum)
    # conservation check: sum of source within ETa-grid bounds, read in strips
    L=T.c; R=T.c+shape[1]*T.a; Tp=T.f; B=T.f+shape[0]*T.e
    w=from_bounds(L,B,R,Tp,s.transform).round_offsets().round_lengths()
    tot=0.0
    for r0 in range(0,int(w.height),2000):
        ww=rasterio.windows.Window(w.col_off,w.row_off+r0,w.width,min(2000,int(w.height)-r0))
        a=s.read(1,window=ww,masked=True); tot+=float(a.sum())
print("source pop within ETa-grid bounds (M):",round(tot/1e6,2)," aggregated grid total (M):",round(dst.sum()/1e6,2))
np.save("pop_on_eta_grid.npy",dst.astype(np.float32))

"""K6 tahap 4: ekspor data dashboard (docs/data) dari data unduhan + hasil tahap 1–2.
Pemakaian: python s4_dashboard_data.py <folder_file_besar> <folder_data_kecil> <folder_output> <folder_docs>
Dashboard hanya membaca berkas yang dibuat skrip ini (tidak ada angka diketik tangan).
"""
import sys, json, os
import numpy as np, pandas as pd, xarray as xr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm, colors
from scipy import signal
import utide

U, D, OUT, DOCS = sys.argv[1:5]
DD = f"{DOCS}/data"; os.makedirs(f"{DD}/img", exist_ok=True)
R = json.load(open(f"{OUT}/data_turunan/hasil_lengkap.json"))
MON = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]

def rnd(x, n=3):
    if x is None: return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, n)

def edges(c):
    c = np.asarray(c, float); d = np.diff(c).mean()
    return float(min(c) - abs(d)/2), float(max(c) + abs(d)/2)

def save_png(da, path, cmap, norm):
    a = da.values.astype(float)
    lat = da[da.dims[0]].values
    if lat[0] < lat[-1]: a = a[::-1]
    rgba = cmap(norm(np.ma.masked_invalid(a)))
    rgba[np.isnan(a), 3] = 0
    plt.imsave(path, rgba)

def colorbar_png(path, cmap, norm, label, log=False):
    fig, ax = plt.subplots(figsize=(3.2, .75)); fig.subplots_adjust(bottom=.6, top=.92, left=.05, right=.95)
    cb = fig.colorbar(cm.ScalarMappable(norm=norm, cmap=cmap), cax=ax, orientation="horizontal")
    cb.set_label(label, fontsize=7); cb.ax.tick_params(labelsize=7)
    fig.savefig(path, dpi=130, transparent=True); plt.close()

layers = {}
def add_layer(key, title, da_t, cmap, norm, unit, frames_label, note):
    """da_t: (frame, lat, lon)"""
    la, lo = da_t.dims[1], da_t.dims[2]
    s, n = edges(da_t[la].values); w, e = edges(da_t[lo].values)
    files = []
    for i in range(da_t.shape[0]):
        fn = f"img/{key}_{i:03d}.png"; save_png(da_t.isel({da_t.dims[0]: i}), f"{DD}/{fn}", cmap, norm); files.append(fn)
    colorbar_png(f"{DD}/img/{key}_cb.png", cmap, norm, unit)
    # nilai grid kasar untuk kursor (tooltip): subsampling
    step = max(1, int(np.ceil(da_t.shape[1] / 30)))
    sub = da_t.isel({la: slice(None, None, step), lo: slice(None, None, step)})
    layers[key] = dict(title=title, bounds=[[s, w], [n, e]], frames=files, labels=frames_label, unit=unit,
                       legend=f"img/{key}_cb.png", note=note,
                       grid=dict(lat=[rnd(v, 3) for v in sub[la].values], lon=[rnd(v, 3) for v in sub[lo].values],
                                 val=[[[rnd(v, 3) for v in row] for row in fr] for fr in sub.values]))

clim_lbl = [f"Klimatologi {m}" for m in MON]

# --- SST OSTIA ---
sst_m = xr.open_dataset(f"{OUT}/data_turunan/D4_sst_bulanan.nc").analysed_sst
sclim = sst_m.groupby("time.month").mean()
add_layer("sst_clim", "SST klimatologi bulanan (OSTIA)", sclim, cm.turbo, colors.Normalize(28.3, 30.6), "SST (°C)", clim_lbl,
          "OSTIA L4 0,05°, rata-rata bulanan 2015–2024.")
add_layer("sst_anom", "Anomali SST musiman (bulan − rata-rata tahunan)", sclim - sclim.mean("month"), cm.RdBu_r,
          colors.Normalize(-1, 1), "ΔSST (°C)", clim_lbl, "Biru di pantai pada Des–Mar = zona dingin upwelling.")
tl = [pd.Timestamp(t).strftime("%b %Y") for t in sst_m.time.values]
add_layer("sst_month", "SST bulanan 2015–2024 (OSTIA)", sst_m, cm.turbo, colors.Normalize(27.5, 31.0), "SST (°C)", tl,
          "Pilih bulan tertentu, mis. Feb 2016 (El Niño kuat) vs Feb 2021 (La Niña).")
# --- Chl ---
chl = xr.open_dataset(f"{D}/chl_cmems_P1M.nc").CHL
cclim = 10 ** np.log10(chl).groupby("time.month").mean()
lnorm = colors.LogNorm(0.05, 3)
add_layer("chl_clim", "Klorofil-a klimatologi bulanan", cclim, cm.viridis, lnorm, "Chl-a (mg/m³, log)", clim_lbl,
          "CMEMS GlobColour L4 4 km; rata-rata geometrik 2015–2024.")
add_layer("chl_month", "Klorofil-a bulanan 2015–2024", chl, cm.viridis, lnorm, "Chl-a (mg/m³, log)",
          [pd.Timestamp(t).strftime("%b %Y") for t in chl.time.values], "Data bulanan; piksel kosong = darat/tanpa data.")
# --- SLA ---
sla = xr.open_dataset(f"{U}/cmems_obs-sl_glo_phy-ssh_my_allsat-demo-l4-duacs-0.125deg_P1D-i_1796523083308.nc").sla
sla_m = sla.resample(time="MS").mean().sel(time=slice("2015-01", "2024-10"))
slac = sla_m.groupby("time.month").mean() * 100
add_layer("sla_clim", "Anomali muka laut (SLA) klimatologi", slac - slac.mean("month"), cm.PuOr_r, colors.Normalize(-8, 8),
          "SLA musiman (cm)", clim_lbl, "DUACS 0,125°; rata-rata tahunan dibuang. Rendah di pantai pada Feb.")
# --- GLORYS arus ---
gl = xr.open_dataset(f"{U}/cmems_mod_glo_phy_my_0.083deg_P1M-m_1796523914252.nc")
uo = gl.uo.sel(depth=slice(0, 50)).mean("depth"); vo = gl.vo.sel(depth=slice(0, 50)).mean("depth")
uc = uo.groupby("time.month").mean(); vc = vo.groupby("time.month").mean()
add_layer("cur_spd", "Kecepatan arus 0–50 m (GLORYS)", np.hypot(uc, vc), cm.magma, colors.Normalize(0, .8), "|u| (m/s)", clim_lbl,
          "Panah putih = arah arus. NGCC ke barat laut pada musim timur, berbalik ke tenggara Des–Mar.")
mld = gl.mlotst.groupby("time.month").mean()
add_layer("mld", "Kedalaman lapisan campuran (GLORYS)", mld, cm.cividis_r, colors.Normalize(8, 30), "MLD (m)", clim_lbl, "mlotst GLORYS12.")

vec = {}
def vectors(key, u, v, step, scale):
    la = [d for d in u.dims if "lat" in d][0]; lo = [d for d in u.dims if "lon" in d][0]
    out = []
    for m in range(12):
        uu = u.isel(month=m).isel({la: slice(None, None, step), lo: slice(None, None, step)})
        vv = v.isel(month=m).isel({la: slice(None, None, step), lo: slice(None, None, step)})
        fr = []
        for i, y in enumerate(uu[la].values):
            for j, x in enumerate(uu[lo].values):
                a, b = float(uu.values[i, j]), float(vv.values[i, j])
                if np.isnan(a): continue
                fr.append([rnd(y, 3), rnd(x, 3), rnd(a, 3), rnd(b, 3)])
        out.append(fr)
    vec[key] = dict(scale=scale, frames=out)
vectors("cur", uc, vc, 3, 0.35)
GR = {"u10": "10u", "v10": "10v"}
def era(v):
    return xr.concat([xr.open_dataset(f"{U}/{y}.grib", engine="cfgrib", backend_kwargs={"indexpath": "", "filter_by_keys": {"shortName": GR[v]}})[v]
                      for y in ["2015-2019", "2020-2024"]], "time")
u10 = era("u10").groupby("time.month").mean(); v10 = era("v10").groupby("time.month").mean()
vectors("wind", u10, v10, 1, 0.045)

# --- garis pantai (GEBCO 0 m) sebagai GeoJSON ---
gb = xr.open_dataset(f"{D}/gebco/gebco_2026_n0.0_s-3.0_w138.0_e141.0.nc").elevation
fig, ax = plt.subplots(); cs = ax.contour(gb.lon[::3], gb.lat[::3], gb[::3, ::3], [-200, 0]); plt.close()
feats = []
for lev, segs in zip(cs.levels, cs.allsegs):
    for sgm in segs:
        if len(sgm) < 8: continue
        feats.append(dict(type="Feature", properties=dict(level=float(lev)),
                          geometry=dict(type="LineString", coordinates=[[rnd(p[0], 4), rnd(p[1], 4)] for p in sgm[::2]])))
json.dump(dict(type="FeatureCollection", features=feats), open(f"{DD}/coast.geojson", "w"))

# --- titik analisis & kotak ---
k = R["coast_fit"]["slope_dlat_dlon"]
pts = [dict(id="P1", name="Pantai Sarmi", lat=-1.75, lon=138.8), dict(id="P2", name="Pantai tengah (Mamberamo)", lat=-1.85, lon=139.6),
       dict(id="P3", name="Pantai Jayapura", lat=-2.35, lon=140.6), dict(id="L1", name="Lepas pantai (≈200 km)", lat=-0.6, lon=139.8)]
ts = {}
sst_full = sst_m; chl_l = np.log10(chl); sla_full = sla_m * 100
for p in pts:
    def near(da, la="latitude", lo="longitude"):
        sub = da.sel({la: slice(p["lat"] - .12, p["lat"] + .12), lo: slice(p["lon"] - .12, p["lon"] + .12)})
        return sub.mean([la, lo]).to_series()
    s1 = near(sst_full); c1 = 10 ** near(chl_l); a1 = near(sla_full)
    ts[p["id"]] = dict(time=[t.strftime("%Y-%m") for t in s1.index], sst=[rnd(v, 2) for v in s1.values],
                       chl=[rnd(v, 3) for v in c1.reindex(s1.index).values], sla=[rnd(v, 1) for v in a1.reindex(s1.index).values])

# --- deret pantai gabungan ---
g = pd.read_csv(f"{OUT}/data_turunan/deret_bulanan_gabungan.csv", index_col=0, parse_dates=True)
ek = pd.read_csv(f"{OUT}/data_turunan/D7_ekman_pantai_bulanan.csv", index_col=0, parse_dates=True)
series = dict(time=[t.strftime("%Y-%m") for t in g.index],
              chl=[rnd(10**v, 3) for v in g.log10chl_pantai], sst=[rnd(v, 2) for v in g.sst_pantai], sst_off=[rnd(v, 2) for v in g.sst_lepas],
              sla=[rnd(v*100, 1) for v in g.sla_pantai], d20=[rnd(v, 1) for v in g.D20], u_along=[rnd(v*100, 1) for v in g.u_along],
              M_off=[rnd(v, 2) for v in g.M_off], nino=[rnd(v, 2) for v in g.nino34],
              tau_along=[rnd(v, 4) for v in ek.tau_along.reindex(g.index)])
# lag-korelasi anomali vs Nino3.4
def anom(s): return s - s.groupby(s.index.month).transform("mean")
lagc = {}
for col, lab in [("sst_pantai", "SST pantai"), ("log10chl_pantai", "log10 Chl pantai"), ("sla_pantai", "SLA pantai"),
                 ("D20", "D20"), ("M_off", "Ekman M_off"), ("u_along", "arus sejajar pantai")]:
    y = anom(g[col]); rr = []
    for L in range(-6, 13):
        d = pd.concat([y, g.nino34.shift(L)], axis=1).dropna(); rr.append(rnd(d.corr().iloc[0, 1], 3))
    lagc[lab] = rr
series["lagcorr"] = dict(lags=list(range(-6, 13)), r=lagc)

# --- stasiun pasut Lombrum ---
ds = xr.open_dataset(f"{D}/h400.nc")
sl = ds.sea_level.isel(record_id=0).to_series()["2015":"2024"].astype(float) / 1000
sl[sl < -9] = np.nan
s = sl.dropna()
coef = utide.solve(s.index.to_pydatetime(), s.values, lat=float(ds.lat.values[0]), method="ols", conf_int="none",
                   constit=["M2","S2","N2","K2","K1","O1","P1","Q1","MF","MM","SA","SSA"], verbose=False)
pred = pd.Series(utide.reconstruct(sl.index.to_pydatetime(), coef, verbose=False).h, index=sl.index)
res = sl - pred; res = res - res.mean()
b, a = signal.butter(4, 1/40, fs=1.0)            # lolos-rendah 40 jam
rf = res.interpolate(limit=6)
ok = rf.notna()
rlp = pd.Series(np.nan, index=rf.index)
# filter per segmen kontinu
grp = (ok != ok.shift()).cumsum()
for _, seg in rf[ok].groupby(grp[ok]):
    if len(seg) > 60: rlp.loc[seg.index] = signal.filtfilt(b, a, seg.values)
w = slice("2019-01-01", "2019-02-28")
f_, P_ = signal.welch(sl["2018"].interpolate().dropna().values - sl["2018"].mean(), fs=24, nperseg=24*60)
st = dict(name="Lombrum (UHSLC 400), P. Manus, PNG", lat=float(ds.lat.values[0]), lon=float(ds.lon.values[0]),
          note="Stasiun pasut di folder data adalah Lombrum, bukan Jayapura. Dipakai sebagai stasiun pembanding regional terdekat yang ada di data kelompok.",
          completeness=R["tide_station"]["completeness_pct"], formzahl=R["formzahl"],
          constituents=[dict(name=n, amp_cm=rnd(A*100, 2), phase=rnd(G, 1)) for n, A, G in sorted(zip(coef.name, coef.A, coef.g), key=lambda z: -z[1])],
          hourly=dict(time=[t.strftime("%Y-%m-%d %H:%M") for t in sl[w].index], obs=[rnd(v - sl.mean(), 3) for v in sl[w].values],
                      pred=[rnd(v - pred.mean(), 3) for v in pred[w].values], resid=[rnd(v, 3) for v in res[w].values],
                      lowpass=[rnd(v, 3) for v in rlp[w].values]),
          daily=dict(time=[t.strftime("%Y-%m-%d") for t in res.resample("D").mean().index],
                     resid=[rnd(v*100, 1) for v in res.resample("D").mean().values]),
          spectrum=dict(cpd=[rnd(v, 4) for v in f_[1:]], psd=[float(f"{v:.3e}") for v in P_[1:]]))
mres = res.resample("MS").mean()
jj = pd.concat([g.sla_pantai, mres], axis=1, keys=["a", "b"]).dropna()
st["r_vs_sla_papua"] = rnd(jj.corr().iloc[0, 1], 2)

# --- profil lintas pantai ---
xp = pd.read_csv(f"{OUT}/data_turunan/D4_profil_lintas_pantai.csv")
xprof = {m: dict(km=sub.jarak_km.tolist(), dT=[rnd(v, 3) for v in sub.anomali_C]) for m, sub in xp.groupby("musim", sort=False)}
# --- ringkasan angka yang dipakai halaman ---
out = dict(results=R, layers=layers, vectors=vec, points=pts, point_series=ts, series=series, station=st, xprof=xprof,
           generated=pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M UTC"))
json.dump(out, open(f"{DD}/dashboard.json", "w"), separators=(",", ":"), default=float)
print("ok", os.path.getsize(f"{DD}/dashboard.json") / 1e6, "MB;", len(os.listdir(f"{DD}/img")), "png")

"""K6 tahap 2: ERA5 (D7), OSTIA (D4), GLORYS (D6), DUACS SLA (D3) + gabungan dengan tahap 1.
Pemakaian: python s2_main.py <folder_file_besar> <folder_data_kecil> <folder_output>
"""
import sys, json
import numpy as np, pandas as pd, xarray as xr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

U, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
res = json.load(open(f"{OUT}/data_turunan/hasil_tahap1.json"))
MON = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]
SEAS = {"DJF (monsun barat laut)": [12, 1, 2], "MAM (peralihan I)": [3, 4, 5],
        "JJA (monsun tenggara)": [6, 7, 8], "SON (peralihan II)": [9, 10, 11]}

# ---------- konstanta ----------
OMEGA = 7.2921e-5; g = 9.81; rho_w = 1025.0; rho_a = 1.22; Cd = 1.3e-3
lat0 = -2.5
f0 = 2 * OMEGA * np.sin(np.radians(lat0))
beta = 2 * OMEGA * np.cos(np.radians(lat0)) / 6.371e6
res["konstanta"] = dict(f_2p5S=f0, beta=beta, rho_w=rho_w, rho_a=rho_a, Cd=Cd)

# ---------- garis pantai (dari GEBCO, tahap 1) ----------
k = res["coast_fit"]["slope_dlat_dlon"]
gb = xr.open_dataset(f"{D}/gebco/gebco_2026_n0.0_s-3.0_w138.0_e141.0.nc").elevation
pts = []
for lon in np.arange(138.2, 140.9, 0.1):
    col = gb.sel(lon=lon, method="nearest"); land = col.lat.values[col.values > 0]
    if len(land): pts.append((lon, land.max()))
pts = np.array(pts); cf = np.polyfit(pts[:, 0], pts[:, 1], 1)
coast_lat = lambda lon: np.polyval(cf, lon)
theta = np.arctan(cf[0])                               # sudut garis pantai dari timur (rad, negatif = ke ESE)
e_al = np.array([np.cos(theta), np.sin(theta)])        # arah sejajar pantai (+ = ke ESE, menuju Jayapura)
e_off = np.array([-np.sin(theta), np.cos(theta)])      # arah tegak lurus ke laut (NNE)
res["sumbu_pantai"] = dict(along_unit=e_al.round(3).tolist(), offshore_unit=e_off.round(3).tolist(),
                           along_bearing_deg=round(float((90 - np.degrees(theta)) % 360), 1),
                           offshore_bearing_deg=round(float(np.degrees(np.arctan2(e_off[0], e_off[1])) % 360), 1))

def dist_from_coast_km(lon, lat):
    return (lat - coast_lat(lon)) * 111.0 * np.cos(theta)

def coastal_mask(da, dmin, dmax, lonname="longitude", latname="latitude", lonmin=138.3, lonmax=140.8):
    LON, LAT = np.meshgrid(da[lonname].values, da[latname].values)
    d = dist_from_coast_km(LON, LAT)
    m = (d > dmin) & (d < dmax) & (LON >= lonmin) & (LON <= lonmax)
    return xr.DataArray(m, dims=(latname, lonname), coords={latname: da[latname], lonname: da[lonname]})

# ---------- D7 ERA5 angin -> tegangan angin -> transpor Ekman ----------
GRIBNAME = {"u10": "10u", "v10": "10v", "msl": "msl"}
def load_era(var):
    parts = [xr.open_dataset(f"{U}/{y}.grib", engine="cfgrib",
             backend_kwargs={"indexpath": "", "filter_by_keys": {"shortName": GRIBNAME[var]}})[var] for y in ["2015-2019", "2020-2024"]]
    return xr.concat(parts, "time")
u10 = load_era("u10"); v10 = load_era("v10"); msl = load_era("msl")
spd = np.sqrt(u10**2 + v10**2)
tx = rho_a * Cd * spd * u10; ty = rho_a * Cd * spd * v10
tx_m = tx.resample(time="MS").mean(); ty_m = ty.resample(time="MS").mean()
u_m = u10.resample(time="MS").mean(); v_m = v10.resample(time="MS").mean()
mk = coastal_mask(tx_m, 10, 90)
res["era5_titik_pantai"] = int(mk.sum())
TX = tx_m.where(mk).mean(["latitude", "longitude"]).to_series()
TY = ty_m.where(mk).mean(["latitude", "longitude"]).to_series()
UU = u_m.where(mk).mean(["latitude", "longitude"]).to_series(); VV = v_m.where(mk).mean(["latitude", "longitude"]).to_series()
tau_al = TX * e_al[0] + TY * e_al[1]
# Ekman (BBS, f<0): Mx = ty/(rho f), My = -tx/(rho f)
Mx = TY / (rho_w * f0); My = -TX / (rho_w * f0)
M_off = Mx * e_off[0] + My * e_off[1]                    # + = menjauhi pantai = upwelling
ek = pd.DataFrame(dict(u10=UU, v10=VV, tau_x=TX, tau_y=TY, tau_along=tau_al, M_offshore_m2s=M_off))
ek.index.name = "time"; ek.to_csv(f"{OUT}/data_turunan/D7_ekman_pantai_bulanan.csv")
clim = ek.groupby(ek.index.month).mean()
res["ekman_bulanan_klim"] = {MON[m-1]: dict(u10=round(r.u10, 2), v10=round(r.v10, 2), tau_along_Nm2=round(r.tau_along, 4),
                             M_off_m2s=round(r.M_offshore_m2s, 2), per_100km_Sv=round(r.M_offshore_m2s * 1e5 / 1e6, 2))
                             for m, r in clim.iterrows()}
sea = {}
for s, ms in SEAS.items():
    sub = ek[ek.index.month.isin(ms)]
    w = np.hypot(sub.u10.mean(), sub.v10.mean())
    wdir = (np.degrees(np.arctan2(-sub.u10.mean(), -sub.v10.mean())) % 360)   # arah datang angin
    sea[s] = dict(wind_speed_ms=round(float(w), 2), wind_from_deg=round(float(wdir), 0),
                  tau_along=round(float(sub.tau_along.mean()), 4), M_off_m2s=round(float(sub.M_offshore_m2s.mean()), 2),
                  M_off_per100km_Sv=round(float(sub.M_offshore_m2s.mean() * 1e5 / 1e6), 2),
                  w_coastal_m_per_day_30km=round(float(sub.M_offshore_m2s.mean() / 30e3 * 86400), 2))
res["ekman_musim"] = sea

# Ekman pumping w_E = curl(tau/(rho f)) — dihitung dengan f(y) bervariasi
lat = tx_m.latitude; fy = 2 * OMEGA * np.sin(np.radians(lat))
fy = fy.where(np.abs(lat) > 0.3)                      # hindari f=0 tepat di ekuator
dx = 111e3 * np.cos(np.radians(lat)) * 0.25; dy = 111e3 * 0.25
txc = tx_m.groupby("time.month").mean(); tyc = ty_m.groupby("time.month").mean()
curl_tf = (tyc / (rho_w * fy)).differentiate("longitude") / (dx / 0.25) - (txc / (rho_w * fy)).differentiate("latitude") / (dy / 0.25)
wE = curl_tf * 86400                                  # m/hari
offmk = coastal_mask(tx_m, 100, 300)
res["wE_lepas_pantai_m_per_hari"] = {MON[m-1]: round(float(wE.sel(month=m).where(offmk).mean()), 2) for m in range(1, 13)}

# Kedalaman Ekman D_E = pi*sqrt(2 Az/|f|), Az = 0.01 m2/s (tipikal)
Az = 1e-2
res["kedalaman_ekman_m"] = dict(Az=Az, D_E_2p5S=round(float(np.pi * np.sqrt(2 * Az / abs(f0))), 0),
                                D_E_1S=round(float(np.pi * np.sqrt(2 * Az / abs(2*OMEGA*np.sin(np.radians(1))))), 0),
                                D_E_0p5S=round(float(np.pi * np.sqrt(2 * Az / abs(2*OMEGA*np.sin(np.radians(0.5))))), 0),
                                spinup_inertial_days_2p5S=round(float(2 * np.pi / abs(f0) / 86400), 1))

# ---------- D10 Nino3.4 ----------
n34 = pd.read_csv(f"{OUT}/data_turunan/D10_nino34_2015_2024.csv", index_col=0, parse_dates=True).iloc[:, 0]

# ---------- D4 SST OSTIA ----------
sst = xr.open_dataset(f"{U}/METOFFICE-GLO-SST-L4-REP-OBS-SST_1796523277481.nc").analysed_sst - 273.15
sst_m = sst.resample(time="MS").mean()
sclim = sst_m.groupby("time.month").mean()
sst_m.to_netcdf(f"{OUT}/data_turunan/D4_sst_bulanan.nc")
mk_s = coastal_mask(sst_m, 3, 50)
sst_coast = sst_m.where(mk_s).mean(["latitude", "longitude"]).to_series()
mk_off = coastal_mask(sst_m, 150, 300)
sst_off = sst_m.where(mk_off).mean(["latitude", "longitude"]).to_series()
sc = sst_coast.groupby(sst_coast.index.month).mean(); so = sst_off.groupby(sst_off.index.month).mean()
res["sst_klim_pantai_C"] = {MON[m-1]: round(float(v), 2) for m, v in sc.items()}
res["sst_klim_lepas_C"] = {MON[m-1]: round(float(v), 2) for m, v in so.items()}
res["sst_beda_pantai_minus_lepas"] = {MON[m-1]: round(float(sc[m] - so[m]), 2) for m in range(1, 13)}
# Profil lintas pantai untuk lebar zona dingin: anomali (bulan dingin) - rata2 tahunan, binning jarak
LON, LAT = np.meshgrid(sst.longitude.values, sst.latitude.values)
DIST = dist_from_coast_km(LON, LAT)
along_ok = (LON >= 138.3) & (LON <= 140.8)
coldest = int(sc.idxmin())
prof_rows = []
anom_map = {}
for s, ms in SEAS.items():
    a = sclim.sel(month=ms).mean("month") - sclim.mean("month")
    anom_map[s] = a
    bins = np.arange(0, 310, 10)
    vals = [float(np.nanmean(a.values[(DIST >= b0) & (DIST < b0 + 10) & along_ok])) for b0 in bins]
    for b0, v in zip(bins, vals): prof_rows.append(dict(musim=s, jarak_km=b0 + 5, anomali_C=v))
prof = pd.DataFrame(prof_rows); prof.to_csv(f"{OUT}/data_turunan/D4_profil_lintas_pantai.csv", index=False)
# lebar zona dingin: jarak dimana (SST - SST lepas 250-300 km) turun ke 1/e dari nilai pantai, pada bulan pantai paling dingin relatif
diff = (sc - so)
cold_m = int(diff.idxmin())
a = sclim.sel(month=cold_m)
bins = np.arange(0, 310, 10)
pr = np.array([float(np.nanmean(a.values[(DIST >= b0) & (DIST < b0 + 10) & along_ok])) for b0 in bins])
ref = np.nanmean(pr[(bins >= 230)])
rel = pr - ref
if rel[0] < 0:
    th = rel[0] / np.e
    idx = np.where(rel > th)[0]; idx = idx[idx > 0]
    width = float(bins[idx[0]] + 5) if len(idx) else np.nan
else:
    width = np.nan
res["lebar_zona_dingin"] = dict(bulan=MON[cold_m-1], SST_pantai_minus_ref_C=round(float(rel[0]), 2),
                                lebar_efolding_km=width, metode="profil SST klimatologi bulan dengan kontras pantai–lepas terbesar; ref = rerata 230–300 km")

# ---------- D6 GLORYS: arus pantai, MLD, termoklin, N2 dan c1 ----------
gl = xr.open_dataset(f"{U}/cmems_mod_glo_phy_my_0.083deg_P1M-m_1796523914252.nc")
mk_g = coastal_mask(gl.uo.isel(time=0, depth=0), 5, 60)
uo = gl.uo.sel(depth=slice(0, 50)).mean("depth"); vo = gl.vo.sel(depth=slice(0, 50)).mean("depth")
ual = (uo * e_al[0] + vo * e_al[1]).where(mk_g).mean(["latitude", "longitude"]).to_series()
uof = (uo * e_off[0] + vo * e_off[1]).where(mk_g).mean(["latitude", "longitude"]).to_series()
ua = ual.groupby(ual.index.month).mean()
res["arus_pantai_glorys_0_50m"] = {MON[m-1]: dict(along_ms=round(float(v), 3),
                                    arah="ke tenggara (ESE, menuju Jayapura)" if v > 0 else "ke barat laut (WNW, menuju Sarmi)")
                                    for m, v in ua.items()}
res["arus_pantai_musim"] = {s: round(float(ual[ual.index.month.isin(ms)].mean()), 3) for s, ms in SEAS.items()}
pd.DataFrame(dict(u_along=ual, u_offshore=uof)).to_csv(f"{OUT}/data_turunan/D6_arus_pantai_bulanan.csv")
# MLD
mld = gl.mlotst.where(mk_g).mean(["latitude", "longitude"]).to_series()
res["mld_klim_m"] = {MON[m-1]: round(float(v), 1) for m, v in mld.groupby(mld.index.month).mean().items()}
# D20 (kedalaman isoterm 20 C) sebagai proksi termoklin
th = gl.thetao.where(mk_g).mean(["latitude", "longitude"])
def d20(prof):
    z = prof.depth.values; t = prof.values
    ok = ~np.isnan(t)
    z, t = z[ok], t[ok]
    if len(t) < 2 or t.min() > 20: return np.nan
    i = np.where(t < 20)[0][0]
    return float(np.interp(20, [t[i], t[i-1]], [z[i], z[i-1]]))
d20s = pd.Series([d20(th.isel(time=i)) for i in range(th.sizes["time"])], index=pd.to_datetime(th.time.values))
res["d20_klim_m"] = {MON[m-1]: round(float(v), 1) for m, v in d20s.groupby(d20s.index.month).mean().items()}
d20s.to_csv(f"{OUT}/data_turunan/D6_d20_pantai.csv", header=["D20_m"])
# N2 dan kecepatan gelombang internal mode-1 (profil rata-rata lepas pantai dalam)
mk_deep = coastal_mask(gl.uo.isel(time=0, depth=0), 60, 200)
T = gl.thetao.where(mk_deep).mean(["time", "latitude", "longitude"]).values
S = gl.so.where(mk_deep).mean(["time", "latitude", "longitude"]).values
z = gl.depth.values
ok = ~np.isnan(T); T, S, z = T[ok], S[ok], z[ok]
# densitas: persamaan keadaan linier sederhana (UNESCO aprox) — cukup untuk N2
def rho_eos(T, S, p=0):
    # EOS-80 permukaan (Millero & Poisson 1981) tanpa koreksi tekanan; untuk N2 dipakai densitas potensial
    rho0 = (999.842594 + 6.793952e-2*T - 9.095290e-3*T**2 + 1.001685e-4*T**3 - 1.120083e-6*T**4 + 6.536332e-9*T**5)
    A = 8.24493e-1 - 4.0899e-3*T + 7.6438e-5*T**2 - 8.2467e-7*T**3 + 5.3875e-9*T**4
    B = -5.72466e-3 + 1.0227e-4*T - 1.6546e-6*T**2
    C = 4.8314e-4
    return rho0 + A*S + B*S**1.5 + C*S**2
rho = rho_eos(T, S)
zi = np.arange(1, z.max(), 2.0)
rhoi = np.interp(zi, z, rho)
N2 = g / rho_w * np.gradient(rhoi, zi); N2 = np.clip(N2, 1e-7, None)
# Sturm–Liouville: w'' + N2/c2 w = 0, w(0)=w(H)=0 (rigid lid), H = dasar profil (541 m — batas data)
def mode1_speed(N2, dz):
    n = len(N2); Dm = (np.diag(-2*np.ones(n)) + np.diag(np.ones(n-1), 1) + np.diag(np.ones(n-1), -1)) / dz**2
    A = -np.diag(1/N2) @ Dm
    ev = np.sort(np.real(np.linalg.eigvals(A)))
    ev = ev[ev > 0]
    return 1/np.sqrt(ev[0])
c1_541 = mode1_speed(N2, 2.0)
# dua lapis tereduksi: H1 = D20, g' dari beda densitas rata-rata atas (0-D20) dan bawah (D20-541)
H1 = float(np.nanmean(d20s))
r1 = rhoi[zi < H1].mean(); r2 = rhoi[zi >= H1].mean()
gp = g * (r2 - r1) / rho_w
H2 = 4000.0
c_2l = np.sqrt(gp * H1 * H2 / (H1 + H2))
res["gelombang_internal"] = dict(N2_max_s2=float(N2.max()), z_N2max_m=float(zi[np.argmax(N2)]),
                                 c1_SL_541m_ms=round(float(c1_541), 2), H1_D20_m=round(H1, 1), gprime=round(float(gp), 4),
                                 c_2lapis_ms=round(float(c_2l), 2))
c_use = float(c_2l)
R = c_use / abs(f0); Req = np.sqrt(c_use / beta)
res["radius_deformasi"] = dict(c_dipakai_ms=round(c_use, 2), R_2p5S_km=round(R/1e3, 0), R_eq_km=round(Req/1e3, 0),
                               jarak_2p5S_ke_ekuator_km=round(2.5*111, 0),
                               R_c1SL_km=round(float(c1_541/abs(f0)/1e3), 0))
pd.DataFrame(dict(z=zi, rho=rhoi, N2=N2)).to_csv(f"{OUT}/data_turunan/D6_profil_N2.csv", index=False)

# ---------- D3 SLA ----------
sl = xr.open_dataset(f"{U}/cmems_obs-sl_glo_phy-ssh_my_allsat-demo-l4-duacs-0.125deg_P1D-i_1796523083308.nc")
sla_m = sl.sla.resample(time="MS").mean()
mk_a = coastal_mask(sla_m, 5, 60)
sla_c = sla_m.where(mk_a).mean(["latitude", "longitude"]).to_series()
sla_c = sla_c[: "2024-10-01"]                         # Nov 2024 hanya 19 hari
slc = sla_c.groupby(sla_c.index.month).mean()
res["sla_pantai_klim_cm"] = {MON[m-1]: round(float((v - slc.mean())*100), 1) for m, v in slc.items()}
sla_c.to_csv(f"{OUT}/data_turunan/D3_sla_pantai_bulanan.csv", header=["sla_m"])
# korelasi SLA pantai vs residu stasiun Lombrum (sinyal regional)
lr = pd.read_csv(f"{OUT}/data_turunan/D1_lombrum_residu_bulanan_m.csv", index_col=0, parse_dates=True).iloc[:, 0]
jj = pd.concat([sla_c, lr], axis=1, keys=["sla", "lomb"]).dropna()
res["korelasi_sla_pantai_vs_lombrum"] = dict(r=round(float(jj.corr().iloc[0, 1]), 2), n=len(jj))

# ---------- regresi terhadap Nino3.4 (anomali bulanan) ----------
def anom(s): return s - s.groupby(s.index.month).transform("mean")
def reg(y, name, unit, lags=(0, 1, 2, 3, 4, 6)):
    out = {}
    for L in lags:
        x = n34.shift(L)
        d = pd.concat([anom(y), x], axis=1, keys=["y", "x"]).dropna()
        b = np.polyfit(d.x, d.y, 1); r = np.corrcoef(d.x, d.y)[0, 1]
        out[f"lag{L}"] = dict(slope=round(float(b[0]), 4), r=round(float(r), 2), n=len(d))
    best = max(out, key=lambda k: abs(out[k]["r"]))
    return dict(satuan=f"{unit} per °C Niño3.4", lag0=out["lag0"], terbaik=best, nilai_terbaik=out[best])
res["regresi_nino"] = dict(
    SST_pantai=reg(sst_coast, "SST", "°C"),
    SLA_pantai=reg(sla_c * 100, "SLA", "cm"),
    D20=reg(d20s, "D20", "m"),
    M_off=reg(ek.M_offshore_m2s, "M_off", "m2/s"))
# SST regresi per piksel (peta)
sa = sst_m.groupby("time.month") - sclim
nn = xr.DataArray(n34.reindex(pd.to_datetime(sst_m.time.values)).values, dims="time", coords={"time": sst_m.time})
xm = nn.mean(); cov = ((nn - xm) * (sa - sa.mean("time"))).mean("time"); slope_sst = cov / nn.var()
r_sst = cov / (nn.std() * sa.std("time"))
xr.Dataset(dict(slope_C_per_C=slope_sst, r=r_sst)).to_netcdf(f"{OUT}/data_turunan/D4_regresi_sst_nino.nc")
# chl pantai (dari tahap 1) juga dengan lag
chl = xr.open_dataset(f"{D}/chl_cmems_P1M.nc").CHL
mk_c = coastal_mask(chl.isel(time=0), 3, 50)
chl_c = np.log10(chl).where(mk_c).mean(["latitude", "longitude"]).to_series()
res["chl_pantai_klim_mgm3"] = {MON[m-1]: round(float(10**v), 3) for m, v in chl_c.groupby(chl_c.index.month).mean().items()}
res["regresi_nino"]["log10Chl_pantai"] = reg(chl_c, "chl", "log10(mg/m3)")
# korelasi musiman: Chl vs M_off dan SST pantai
dd = pd.concat([chl_c, ek.M_offshore_m2s, sst_coast, d20s, ual], axis=1, keys=["chl", "M", "sst", "d20", "ual"]).dropna()
res["korelasi_bulanan_mentah"] = {k: round(float(v), 2) for k, v in dd.corr()["chl"].items()}
ac = dd.apply(anom)
res["korelasi_anomali"] = {k: round(float(v), 2) for k, v in ac.corr()["chl"].items()}
pd.concat([chl_c.rename("log10chl_pantai"), sst_coast.rename("sst_pantai"), sst_off.rename("sst_lepas"),
           sla_c.rename("sla_pantai"), d20s.rename("D20"), ual.rename("u_along"), ek.M_offshore_m2s.rename("M_off"),
           n34.rename("nino34")], axis=1).to_csv(f"{OUT}/data_turunan/deret_bulanan_gabungan.csv")

# ---------- fluks panas ERA5 (budget lapisan campuran, orde besaran) ----------
fl = {}
for vn in ["ssr", "str", "slhf", "sshf"]:
    parts = [xr.open_dataset(f"{U}/{y}.grib", engine="cfgrib", backend_kwargs={"indexpath": "", "filter_by_keys": {"shortName": vn}})[vn]
             .stack(t=("time", "step")) for y in ["2015-2019", "2020-2024"]]
    a = xr.concat(parts, "t") / 3600.0
    vt = (a.time + a.step).values
    a = a.assign_coords(vt=("t", vt)).swap_dims(t="vt").drop_vars(["t", "time", "step"], errors="ignore")
    a = a.where(mk).mean(["latitude", "longitude"]).to_series().sort_index()
    fl[vn] = a.resample("MS").mean()
Q = (fl["ssr"] + fl["str"] + fl["slhf"] + fl["sshf"])
Qc = Q.groupby(Q.index.month).mean()
res["Qnet_klim_Wm2"] = {MON[m-1]: round(float(v), 0) for m, v in Qc.items()}
# laju pemanasan oleh Qnet vs tendensi SST di lapisan campuran
mldc = pd.Series(res["mld_klim_m"]).values
dTdt_Q = Qc.values / (rho_w * 3990 * mldc) * 86400 * 30   # °C/bulan
dsst = np.gradient(np.r_[sc.values[-1], sc.values, sc.values[0]])[1:-1]
res["budget_panas_C_per_bulan"] = {MON[i]: dict(Qnet=round(float(dTdt_Q[i]), 2), dSST_dt=round(float(dsst[i]), 2),
                                   residu_laut=round(float(dsst[i] - dTdt_Q[i]), 2)) for i in range(12)}

json.dump(res, open(f"{OUT}/data_turunan/hasil_lengkap.json", "w"), indent=1, default=float)

# =================== GAMBAR ===================
F = f"{OUT}/figs"
# 1 angin & Ekman klimatologi
fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
m = np.arange(1, 13)
ax[0].quiver(m, np.zeros(12), clim.u10, clim.v10, scale=40, width=.004)
ax[0].set_ylim(-1, 1); ax[0].set_yticks([]); ax[0].set_title("Angin 10 m ERA5 rata-rata pita pantai (10–90 km), klimatologi 2015–2024")
for i in m: ax[0].text(i, -.6, f"{np.hypot(clim.u10[i], clim.v10[i]):.1f} m/s", ha="center", fontsize=8)
cols = ["tab:blue" if v > 0 else "tab:red" for v in clim.M_offshore_m2s]
ax[1].bar(m, clim.M_offshore_m2s, color=cols); ax[1].axhline(0, c="k", lw=.8)
ax[1].set_ylabel("M tegak lurus pantai (m²/s)\n+ menjauhi pantai = upwelling")
ax[1].set_xticks(m, MON); ax[1].set_title(f"Transpor Ekman lintas pantai, f(2,5° LS) = {f0:.2e} s⁻¹")
fig.tight_layout(); fig.savefig(f"{F}/B3a_ekman_musiman.png", dpi=130); plt.close()
# 2 peta angin musiman + anomali SST
fig, axs = plt.subplots(2, 2, figsize=(12, 10))
for ax, (s, ms) in zip(axs.flat, SEAS.items()):
    a = anom_map[s]
    p = ax.pcolormesh(a.longitude, a.latitude, a, cmap="RdBu_r", vmin=-1, vmax=1)
    uu = u_m.sel(time=u_m.time.dt.month.isin(ms)).mean("time"); vv = v_m.sel(time=v_m.time.dt.month.isin(ms)).mean("time")
    ax.quiver(uu.longitude, uu.latitude, uu, vv, scale=60)
    ax.contour(gb.lon, gb.lat, gb, [0], colors="k", linewidths=.8)
    ax.set_title(s); ax.set_xlim(138, 141); ax.set_ylim(-3, 0)
fig.colorbar(p, ax=axs, label="anomali SST musiman terhadap rata-rata tahunan (°C)", shrink=.6)
fig.suptitle("SST OSTIA (anomali musiman) dan angin ERA5")
fig.savefig(f"{F}/B3b_peta_sst_angin_musiman.png", dpi=110); plt.close()
# 3 profil lintas pantai
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(bins + 5, rel, "o-", label=f"SST {MON[cold_m-1]} relatif ke 230–300 km")
ax.axvline(R/1e3, c="r", ls="--", label=f"R = {R/1e3:.0f} km")
if not np.isnan(width): ax.axvline(width, c="b", ls=":", label=f"lebar e-folding = {width:.0f} km")
ax.axhline(0, c="k", lw=.6); ax.set_xlabel("jarak dari pantai (km)"); ax.set_ylabel("°C"); ax.legend()
ax.set_title("Lebar zona dingin vs radius deformasi baroklinik")
fig.tight_layout(); fig.savefig(f"{F}/B3c_lebar_zona_dingin_vs_R.png", dpi=130); plt.close()
# 4 arus pantai GLORYS
fig, ax = plt.subplots(2, 1, figsize=(10, 7))
ax[0].bar(m, ua.values * 100, color=["tab:green" if v > 0 else "tab:purple" for v in ua.values])
ax[0].axhline(0, c="k", lw=.8); ax[0].set_xticks(m, MON); ax[0].set_ylabel("cm/s (+ ke ESE)")
ax[0].set_title("Arus sejajar pantai GLORYS 0–50 m (5–60 km dari pantai), klimatologi")
ax[1].plot(ual.index, ual * 100, c="k"); ax[1].axhline(0, c="k", lw=.5); ax[1].set_ylabel("cm/s")
ax[1].set_title("Deret bulanan 2015–2024")
fig.tight_layout(); fig.savefig(f"{F}/B3d_arus_pantai_glorys.png", dpi=130); plt.close()
# 5 peta arus musiman GLORYS
fig, axs = plt.subplots(1, 2, figsize=(13, 5.5))
for ax, ms, s in zip(axs, [[12, 1, 2], [6, 7, 8]], ["DJF", "JJA"]):
    uu = uo.sel(time=uo.time.dt.month.isin(ms)).mean("time"); vv = vo.sel(time=vo.time.dt.month.isin(ms)).mean("time")
    sp = np.hypot(uu, vv)
    p = ax.pcolormesh(uu.longitude, uu.latitude, sp, cmap="viridis", vmin=0, vmax=.6)
    ax.quiver(uu.longitude[::2], uu.latitude[::2], uu[::2, ::2], vv[::2, ::2], scale=8, color="w")
    ax.contour(gb.lon, gb.lat, gb, [0], colors="k", linewidths=.8); ax.set_title(f"Arus 0–50 m GLORYS {s}")
fig.colorbar(p, ax=axs, label="m/s"); fig.savefig(f"{F}/B3e_peta_arus_glorys.png", dpi=110); plt.close()
# 6 siklus musiman gabungan
fig, ax = plt.subplots(5, 1, figsize=(9, 12), sharex=True)
ax[0].bar(m, clim.M_offshore_m2s); ax[0].set_ylabel("M_off (m²/s)")
ax[1].plot(m, sc.values, "o-", label="pantai"); ax[1].plot(m, so.values, "s-", label="lepas 150–300 km"); ax[1].legend(); ax[1].set_ylabel("SST °C")
ax[2].plot(m, list(res["chl_pantai_klim_mgm3"].values()), "o-g"); ax[2].set_ylabel("Chl pantai mg/m³")
ax[3].plot(m, list(res["d20_klim_m"].values()), "o-"); ax[3].invert_yaxis(); ax[3].set_ylabel("D20 (m)")
ax[4].plot(m, list(res["sla_pantai_klim_cm"].values()), "o-k"); ax[4].set_ylabel("SLA pantai cm")
ax[4].set_xticks(m, MON); ax[0].set_title("Siklus musiman pantai Sarmi–Jayapura 2015–2024")
fig.tight_layout(); fig.savefig(f"{F}/B4_siklus_musiman_gabungan.png", dpi=120); plt.close()
# 7 regresi Nino
fig, axs = plt.subplots(1, 3, figsize=(16, 4.8))
p = axs[0].pcolormesh(slope_sst.longitude, slope_sst.latitude, slope_sst, cmap="RdBu_r", vmin=-.4, vmax=.4)
axs[0].contour(gb.lon, gb.lat, gb, [0], colors="k", linewidths=.8); fig.colorbar(p, ax=axs[0], label="°C per °C"); axs[0].set_title("Regresi anomali SST thd Niño3.4")
d = pd.concat([anom(sst_coast), n34], axis=1, keys=["y", "x"]).dropna()
axs[1].scatter(d.x, d.y, s=8); b = np.polyfit(d.x, d.y, 1); axs[1].plot(d.x, np.polyval(b, d.x), "r")
axs[1].set_xlabel("Niño3.4"); axs[1].set_ylabel("anomali SST pantai (°C)"); axs[1].set_title(f"r={np.corrcoef(d.x, d.y)[0,1]:.2f}, b={b[0]:.2f}")
d = pd.concat([anom(chl_c), n34], axis=1, keys=["y", "x"]).dropna()
axs[2].scatter(d.x, d.y, s=8, c="g"); b = np.polyfit(d.x, d.y, 1); axs[2].plot(d.x, np.polyval(b, d.x), "r")
axs[2].set_xlabel("Niño3.4"); axs[2].set_ylabel("anomali log10 Chl pantai"); axs[2].set_title(f"r={np.corrcoef(d.x, d.y)[0,1]:.2f}, b={b[0]:.3f}")
fig.tight_layout(); fig.savefig(f"{F}/B3f_regresi_nino.png", dpi=120); plt.close()
# 8 N2
fig, ax = plt.subplots(1, 2, figsize=(8, 6), sharey=True)
ax[0].plot(rhoi - 1000, zi); ax[0].invert_yaxis(); ax[0].set_xlabel("σθ (kg/m³)"); ax[0].set_ylabel("kedalaman (m)")
ax[1].plot(N2, zi); ax[1].set_xlabel("N² (s⁻²)"); ax[1].axhline(H1, c="r", ls="--", label="D20")
ax[1].legend(); fig.suptitle("Profil densitas & N² GLORYS (60–200 km lepas pantai)")
fig.tight_layout(); fig.savefig(f"{F}/B3g_profil_N2.png", dpi=120); plt.close()
print(json.dumps({k: v for k, v in res.items() if k not in ("tide_constituents",)}, indent=1, default=float))

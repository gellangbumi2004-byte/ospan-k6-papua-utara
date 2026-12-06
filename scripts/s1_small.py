"""K6 tahap 1: pasut (D1), klorofil (D5), Nino3.4 (D10), GEBCO (D8)."""
import sys, json
import numpy as np, pandas as pd, xarray as xr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import utide

D = sys.argv[1]; OUT = sys.argv[2]
res = {}

# ---------- D1 pasut Lombrum (UHSLC 400) ----------
ds = xr.open_dataset(f"{D}/h400.nc")
sl = ds.sea_level.isel(record_id=0).to_series()["2015":"2024"].astype(float)
sl[sl < -9000] = np.nan
# QC spike: buang |z|>5 terhadap median bergerak 25 jam
med = sl.rolling(25, center=True, min_periods=12).median()
dev = sl - med
spk = (dev.abs() > 5 * dev.abs().median() * 1.4826 + 1e-9) & (dev.abs() > 300)
sl[spk] = np.nan
res["tide_station"] = dict(name=str(ds.station_name.values[0].decode()), lat=float(ds.lat.values[0]),
                           lon=float(ds.lon.values[0]), completeness_pct=round(float(sl.notna().mean()*100), 1),
                           spikes_removed=int(spk.sum()))
s = sl.dropna()
t = s.index.to_pydatetime()
coef = utide.solve(t, s.values / 1000.0, lat=float(ds.lat.values[0]), method="ols", conf_int="none",
                   constit=["M2","S2","N2","K2","K1","O1","P1","Q1","MF","MM","SA","SSA"], verbose=False)
cons = {n: dict(amp_m=round(float(a), 4), phase_deg=round(float(g), 1))
        for n, a, g in zip(coef.name, coef.A, coef.g)}
res["tide_constituents"] = cons
F = (cons["K1"]["amp_m"] + cons["O1"]["amp_m"]) / (cons["M2"]["amp_m"] + cons["S2"]["amp_m"])
res["formzahl"] = round(F, 2)
tide = utide.reconstruct(sl.index.to_pydatetime(), coef, verbose=False).h
resid = sl / 1000.0 - tide
resid = resid - resid.mean()
daily_res = resid.resample("D").mean()
mon_res = resid.resample("MS").mean()
clim_res = mon_res.groupby(mon_res.index.month).mean()
res["residual_monthly_clim_cm"] = {int(k): round(float(v*100), 1) for k, v in clim_res.items()}
mon_res.to_csv(f"{OUT}/data_turunan/D1_lombrum_residu_bulanan_m.csv", header=["residu_m"])

fig, ax = plt.subplots(3, 1, figsize=(10, 8))
w = slice("2019-01-01", "2019-01-31")
ax[0].plot((sl/1000)[w].index, (sl/1000)[w] - (sl/1000).mean(), lw=.8, label="observasi")
ax[0].plot(sl[w].index, pd.Series(tide, index=sl.index)[w] - np.nanmean(tide), lw=.8, label="prediksi harmonik")
ax[0].set_ylabel("m"); ax[0].legend(); ax[0].set_title("Lombrum (UHSLC 400) Jan 2019: observasi vs pasut")
ax[1].plot(daily_res.index, daily_res*100, lw=.5, c="gray"); ax[1].plot(mon_res.index, mon_res*100, c="k")
ax[1].set_ylabel("cm"); ax[1].set_title("Residu non-pasut (harian & bulanan)")
ax[2].bar(clim_res.index, clim_res*100); ax[2].set_xlabel("bulan"); ax[2].set_ylabel("cm")
ax[2].set_title("Klimatologi bulanan residu muka laut 2015–2024")
fig.tight_layout(); fig.savefig(f"{OUT}/figs/D1_pasut_lombrum.png", dpi=130); plt.close()

# ---------- D10 Nino3.4 ----------
n = pd.read_csv(f"{D}/nino34.long.anom.csv", skiprows=1, header=None, names=["date","nino"])
n["date"] = pd.to_datetime(n["date"]); n = n.set_index("date")["nino"].astype(float)
n = n[(n > -90)]["2015":"2024"]
n.to_csv(f"{OUT}/data_turunan/D10_nino34_2015_2024.csv")

# ---------- D5 Klorofil ----------
c = xr.open_dataset(f"{D}/chl_cmems_P1M.nc").CHL.sel(time=slice("2015","2024"))
logc = np.log10(c)
clim = logc.groupby("time.month").mean()
anom = logc.groupby("time.month") - clim
# kotak pantai Sarmi–Jayapura (laut, <~50 km dari pantai) dan lepas pantai
coast = c.sel(latitude=slice(-2.6, -1.4), longitude=slice(138.5, 140.9))
ts_box = np.log10(coast).mean(["latitude","longitude"]).to_series()
mclim = (10**ts_box.groupby(ts_box.index.month).mean())
res["chl_box_monthly_clim_mgm3"] = {int(k): round(float(v), 3) for k, v in mclim.items()}
# regresi anomali log10 chl vs Nino3.4 per piksel
nn = xr.DataArray(n.reindex(pd.to_datetime(c.time.values)).values, dims="time", coords={"time": c.time})
a = anom; valid = a.notnull() & nn.notnull()
xm = nn.where(valid).mean("time"); ym = a.where(valid).mean("time")
cov = ((nn - xm) * (a - ym)).where(valid).sum("time")
var = ((nn - xm) ** 2).where(valid).sum("time")
slope = cov / var
r = cov / np.sqrt(var * ((a - ym) ** 2).where(valid).sum("time"))
ab = anom.sel(latitude=slice(-2.6,-1.4), longitude=slice(138.5,140.9)).mean(["latitude","longitude"]).to_series()
dfr = pd.concat([ab, n], axis=1, keys=["a","n"]).dropna()
b = np.polyfit(dfr.n, dfr.a, 1); rr = np.corrcoef(dfr.n, dfr.a)[0, 1]
res["chl_vs_nino_box"] = dict(slope_log10_per_C=round(float(b[0]), 3), pct_per_C=round(float((10**b[0]-1)*100), 1),
                              r=round(float(rr), 2), n=int(len(dfr)))
xr.Dataset({"chl_clim": 10**clim, "reg_slope_log10_per_C": slope, "reg_r": r}).to_netcdf(f"{OUT}/data_turunan/D5_chl_klim_regresi.nc")

fig, axs = plt.subplots(3, 4, figsize=(14, 9), sharex=True, sharey=True)
for i, ax in enumerate(axs.flat):
    p = ax.pcolormesh(clim.longitude, clim.latitude, 10**clim.isel(month=i), norm=matplotlib.colors.LogNorm(0.05, 2), cmap="viridis")
    ax.set_title(f"bulan {i+1}")
fig.colorbar(p, ax=axs, label="Chl-a (mg m$^{-3}$)", shrink=.6)
fig.suptitle("Klimatologi klorofil-a 2015–2024 (CMEMS GlobColour L4 4 km)")
fig.savefig(f"{OUT}/figs/D5_chl_klimatologi.png", dpi=110); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
p = ax[0].pcolormesh(slope.longitude, slope.latitude, slope, cmap="RdBu_r", vmin=-.15, vmax=.15); fig.colorbar(p, ax=ax[0], label="Δlog10 Chl per °C Niño3.4")
ax[0].set_title("Regresi anomali log10 Chl terhadap Niño3.4")
ax[1].scatter(dfr.n, dfr.a, s=10); ax[1].plot(dfr.n, np.polyval(b, dfr.n), c="r")
ax[1].set_xlabel("Niño3.4 (°C)"); ax[1].set_ylabel("anomali log10 Chl kotak pantai"); ax[1].set_title(f"r = {rr:.2f}")
fig.tight_layout(); fig.savefig(f"{OUT}/figs/D5_chl_regresi_nino.png", dpi=120); plt.close()

# ---------- D8 GEBCO: orientasi pantai ----------
g = xr.open_dataset(f"{D}/gebco/gebco_2026_n0.0_s-3.0_w138.0_e141.0.nc").elevation
pts = []
for lon in np.arange(138.2, 140.9, 0.1):
    col = g.sel(lon=lon, method="nearest")
    land = col.lat.values[col.values > 0]
    if len(land): pts.append((lon, land.max()))
pts = np.array(pts)
k = np.polyfit(pts[:, 0], pts[:, 1], 1)
ang = np.degrees(np.arctan(k[0]))
res["coast_fit"] = dict(slope_dlat_dlon=round(float(k[0]), 3), angle_from_east_deg=round(float(ang), 1),
                        note="pantai Sarmi–Jayapura: garis rata-rata dari GEBCO, laut di utara-timur laut")
# lebar paparan: jarak ke isobat 200 m
shelf = []
for lon in np.arange(138.5, 140.9, 0.25):
    col = g.sel(lon=lon, method="nearest"); land = col.lat.values[col.values > 0]
    if not len(land): continue
    sea = col.where((col.lat > land.max()) & (col < -200), drop=True)
    if len(sea): shelf.append((float(lon), round(float((sea.lat.min() - land.max()) * 111), 1)))
res["shelf_width_km_to_200m"] = shelf
fig, ax = plt.subplots(figsize=(7, 6))
p = ax.pcolormesh(g.lon, g.lat, g, cmap="terrain", vmin=-5000, vmax=3000)
ax.contour(g.lon, g.lat, g, [-1000, -200, 0], colors=["b", "c", "k"], linewidths=.8)
xx = np.linspace(138, 141, 10); ax.plot(xx, np.polyval(k, xx), "r--", label=f"garis pantai rata-rata ({ang:.0f}° dari timur)")
ax.legend(loc="upper right"); fig.colorbar(p, label="elevasi (m)"); ax.set_title("GEBCO 2026: Sarmi–Jayapura")
fig.savefig(f"{OUT}/figs/D8_batimetri.png", dpi=120); plt.close()

json.dump(res, open(f"{OUT}/data_turunan/hasil_tahap1.json", "w"), indent=1)
print(json.dumps(res, indent=1))

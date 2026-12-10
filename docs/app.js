// Dashboard Kelompok 6 – semua angka dibaca dari data/dashboard.json dan data/prediksi_b1.json
const MON = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"];
const fmt = (x, d = 1) => (x === null || x === undefined || isNaN(x)) ? "–" :
  Number(x).toLocaleString("id-ID", {minimumFractionDigits: d, maximumFractionDigits: d});
const sgn = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
const PL = {displaylogo: false, responsive: true};
const LAY = (t, extra = {}) => Object.assign({title: {text: t, font: {size: 14}}, margin: {l: 60, r: 60, t: 40, b: 40},
  paper_bgcolor: "#fff", plot_bgcolor: "#fff", font: {size: 12}, legend: {orientation: "h", y: -0.18}}, extra);
let DB, PRED, R;
const SP = (tr, i) => Object.assign(tr, {xaxis: i > 1 ? 'x' + i : 'x', yaxis: i > 1 ? 'y' + i : 'y'});

// ---------- tab ----------
const drawn = {};
function showTab(id) {
  document.querySelectorAll("nav button").forEach(b => b.classList.toggle("active", b.dataset.tab === id));
  document.querySelectorAll(".tab").forEach(s => s.classList.toggle("active", s.id === id));
  history.replaceState(null, "", "#" + id);
  if (!drawn[id]) { drawn[id] = true; RENDER[id] && RENDER[id](); }
  window.dispatchEvent(new Event("resize"));
  if (id === "peta" && MAP) setTimeout(() => MAP.invalidateSize(), 50);
  if (id === "stasiun" && MAP2) setTimeout(() => MAP2.invalidateSize(), 50);
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => showTab(b.dataset.tab));

// ---------- 1 ringkasan ----------
function renderRingkasan() {
  const e = R.ekman_musim, djf = e["DJF (monsun barat laut)"], jja = e["JJA (monsun tenggara)"];
  const chl = R.chl_pantai_klim_mgm3, dT = R.sst_beda_pantai_minus_lepas;
  const ratio = chl.Feb / chl.Agu;
  const coolMax = Math.min(...Object.values(dT));
  const nc = R.regresi_nino;
  document.getElementById("sum-text").innerHTML = `
  <p><b>Ya, pantai utara Papua punya musim upwelling, tetapi waktunya terbalik dari selatan Jawa: Desember sampai Maret.</b></p>
  <p>Pada musim barat angin bertiup dari barat laut menyusuri pantai Sarmi–Jayapura (rata-rata ${fmt(djf.wind_speed_ms)} m/s). Karena bumi berputar, air permukaan didorong menjauhi pantai, dan air yang lebih dingin serta kaya hara naik menggantikannya.</p>
  <p>Hasilnya terlihat dari satelit: pada Februari air dekat pantai ${fmt(Math.abs(dT.Feb))} °C lebih dingin dari laut lepas, dan klorofil (tanda makanan ikan) ${fmt(ratio)} kali lebih tinggi dibanding Agustus. Arus pantai juga berbalik arah ke tenggara pada bulan-bulan ini.</p>
  <p>Pada Juni–Oktober angin datang dari timur, air permukaan justru menumpuk di pantai, arus pantai kencang ke barat laut, dan perairan pantai miskin hara. Itulah sebabnya ikan pelagis melimpah pada bulan-bulan tertentu saja.</p>
  <p><b>Bisa diprakirakan?</b> Bisa. Waktu musimnya mengikuti kalender angin monsun. El Niño–La Niña terutama mengubah muka laut dan kedalaman lapisan air dingin; pengaruhnya pada kesuburan pantai kecil dibanding angin musiman. Pantau sejak Oktober–November: arah angin (mulai berbalik ke barat laut), suhu laut dekat pantai, citra klorofil, dan prakiraan El Niño (indeks Niño3.4).</p>`;
  document.getElementById("sum-kpi").innerHTML = [
    [`Des–Mar`, "musim upwelling (puncak Feb)"],
    [`${sgn(djf.M_off_m2s)} m²/s`, "transpor Ekman menjauhi pantai, DJF"],
    [`${fmt(ratio)}×`, "klorofil pantai Feb dibanding Agu"],
    [`${fmt(coolMax)} °C`, "SST pantai − laut lepas (Feb)"]].map(([b, s]) => `<div class="kpi"><b>${b}</b><span>${s}</span></div>`).join("");
  const ek = R.ekman_bulanan_klim;
  Plotly.newPlot("sum-chart", [
    {x: MON, y: MON.map(m => ek[m].M_off_m2s), type: "bar", name: "Transpor Ekman lintas pantai (m²/s)",
     marker: {color: MON.map(m => ek[m].M_off_m2s > 0 ? "#1f77b4" : "#d62728")}},
    {x: MON, y: MON.map(m => chl[m]), yaxis: "y2", mode: "lines+markers", name: "Klorofil pantai (mg/m³)", line: {color: "#2ca02c", width: 3}}],
    LAY("Angin mendorong air menjauhi pantai ↔ klorofil naik", {yaxis: {title: "M (m²/s), + = ke laut"},
      yaxis2: {title: "Chl (mg/m³)", overlaying: "y", side: "right"}}), PL);
}

// ---------- 2 peta ----------
let MAP, OVER, VEC, CUR = {layer: "sst_anom", t: 1}, TIMER;
function renderPeta() {
  MAP = L.map("map", {zoomSnap: .25}).setView([-1.5, 139.5], 8);
  L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}",
    {attribution: "Basemap © Esri, GEBCO, NOAA", maxZoom: 13}).addTo(MAP);
  MAP.createPane("vec"); MAP.getPane("vec").style.zIndex = 450;
  fetch("data/coast.geojson").then(r => r.json()).then(g => L.geoJSON(g, {style: f => ({color: f.properties.level === 0 ? "#111" : "#3b6ea8", weight: f.properties.level === 0 ? 1.2 : .8, dashArray: f.properties.level === 0 ? null : "3 3"})}).addTo(MAP));
  L.rectangle([[-3, 138], [-1.5, 141]], {color: "#ff7f0e", weight: 1.5, fill: false, dashArray: "6 4"}).addTo(MAP).bindTooltip("Kotak kartu kasus: 138–141° BT, 1,5–3° LS");
  DB.points.forEach(p => L.circleMarker([p.lat, p.lon], {radius: 5, color: "#000", fillColor: "#fff", fillOpacity: 1}).addTo(MAP).bindTooltip(p.name));
  const sel = document.getElementById("layer");
  Object.entries(DB.layers).forEach(([k, v]) => sel.add(new Option(v.title, k)));
  sel.value = CUR.layer;
  sel.onchange = () => { CUR.layer = sel.value; const n = DB.layers[CUR.layer].frames.length;
    const s = document.getElementById("tslider"); s.max = n - 1; if (CUR.t > n - 1) CUR.t = 0; s.value = CUR.t; drawLayer(); };
  const s = document.getElementById("tslider");
  s.oninput = () => { CUR.t = +s.value; drawLayer(); };
  document.getElementById("play").onclick = (ev) => {
    if (TIMER) { clearInterval(TIMER); TIMER = null; ev.target.textContent = "▶"; return; }
    ev.target.textContent = "⏸";
    TIMER = setInterval(() => { CUR.t = (CUR.t + 1) % DB.layers[CUR.layer].frames.length; s.value = CUR.t; drawLayer(); }, 700);
  };
  document.getElementById("showwind").onchange = drawLayer; document.getElementById("showcur").onchange = drawLayer;
  MAP.on("mousemove", ev => {
    const ly = DB.layers[CUR.layer], g = ly.grid;
    const i = nearestIdx(g.lat, ev.latlng.lat), j = nearestIdx(g.lon, ev.latlng.lng);
    const v = g.val[CUR.t] && g.val[CUR.t][i] ? g.val[CUR.t][i][j] : null;
    document.getElementById("cursor").textContent = `${ev.latlng.lat.toFixed(2)}°, ${ev.latlng.lng.toFixed(2)}° → ${v === null ? "–" : fmt(v, 2)} ${ly.unit}`;
  });
  drawLayer();
  renderXprof();
}
const nearestIdx = (arr, x) => arr.reduce((bi, v, i) => Math.abs(v - x) < Math.abs(arr[bi] - x) ? i : bi, 0);
function drawLayer() {
  const ly = DB.layers[CUR.layer];
  if (OVER) MAP.removeLayer(OVER);
  OVER = L.imageOverlay("data/" + ly.frames[CUR.t], ly.bounds, {opacity: .85}).addTo(MAP);
  document.getElementById("tlabel").textContent = ly.labels[CUR.t];
  document.getElementById("legend").src = "data/" + ly.legend;
  document.getElementById("layerinfo").textContent = ly.note;
  if (VEC) MAP.removeLayer(VEC);
  VEC = L.layerGroup().addTo(MAP);
  const m = ly.frames.length === 12 ? CUR.t : monthOf(ly.labels[CUR.t]);
  if (document.getElementById("showwind").checked) arrows(DB.vectors.wind, m, "#111", 1);
  if (document.getElementById("showcur").checked) arrows(DB.vectors.cur, m, "#fff", 1);
}
const ENM = {Jan: 0, Feb: 1, Mar: 2, Apr: 3, May: 4, Jun: 5, Jul: 6, Aug: 7, Sep: 8, Oct: 9, Nov: 10, Dec: 11};
const monthOf = lbl => ENM[lbl.slice(0, 3)] ?? 0;
function arrows(V, m, color, w) {
  V.frames[m].forEach(([la, lo, u, v]) => {
    const s = V.scale, lat2 = la + v * s, lon2 = lo + u * s;
    const ang = Math.atan2(v, u), h = 0.25 * Math.hypot(u, v) * s;
    L.polyline([[la, lo], [lat2, lon2]], {color, weight: w + .3, pane: "vec", interactive: false}).addTo(VEC);
    L.polyline([[lat2 - h * Math.sin(ang - .5), lon2 - h * Math.cos(ang - .5)], [lat2, lon2], [lat2 - h * Math.sin(ang + .5), lon2 - h * Math.cos(ang + .5)]],
      {color, weight: w + .3, pane: "vec", interactive: false}).addTo(VEC);
  });
}
function renderXprof() {
  const rd = R.radius_deformasi, lz = R.lebar_zona_dingin;
  const cols = ["#1f77b4", "#7f7f7f", "#d62728", "#ff7f0e"];
  const tr = Object.entries(DB.xprof).map(([k, v], i) => ({x: v.km, y: v.dT, name: k, mode: "lines+markers", line: {color: cols[i]}}));
  Plotly.newPlot("xprof", tr, LAY("Anomali SST musiman vs jarak dari pantai", {xaxis: {title: "jarak dari pantai (km)", range: [0, 420]}, yaxis: {title: "°C"},
    shapes: [{type: "line", x0: rd.R_2p5S_km, x1: rd.R_2p5S_km, y0: 0, y1: 1, yref: "paper", line: {color: "red", dash: "dash"}},
             {type: "line", x0: lz.lebar_efolding_km, x1: lz.lebar_efolding_km, y0: 0, y1: 1, yref: "paper", line: {color: "#1f77b4", dash: "dot"}}],
    annotations: [{x: rd.R_2p5S_km, y: 1, yref: "paper", text: `R = ${fmt(rd.R_2p5S_km, 0)} km`, showarrow: false, xanchor: "right"},
                  {x: lz.lebar_efolding_km, y: .92, yref: "paper", text: `lebar zona dingin ${fmt(lz.lebar_efolding_km, 0)} km`, showarrow: false, xanchor: "left"}]}), PL);
  const gi = R.gelombang_internal;
  document.getElementById("xprof-note").innerHTML = `<p>Radius deformasi baroklinik R = c/|f| dengan c = √(g′H₁H₂/(H₁+H₂)) = ${fmt(gi.c_2lapis_ms, 2)} m/s (g′ = ${fmt(gi.gprime, 4)} m/s², H₁ = D20 = ${fmt(gi.H1_D20_m, 0)} m dari GLORYS) dan f(2,5° LS) = ${R.konstanta.f_2p5S.toExponential(2)} s⁻¹ memberi <b>R = ${fmt(rd.R_2p5S_km, 0)} km</b>.</p>
  <p>Lebar zona dingin dari profil SST ${lz.bulan} (e-folding terhadap laut 230–300 km) hanya <b>${fmt(lz.lebar_efolding_km, 0)} km</b>, sekitar ${fmt(100 * lz.lebar_efolding_km / rd.R_2p5S_km, 0)}% dari R. R bahkan lebih besar dari jarak 2,5° LS ke ekuator (${fmt(rd.jarak_2p5S_ke_ekuator_km, 0)} km), jadi pendekatan bidang-f tidak berlaku: lihat tab 4.</p>`;
}

// ---------- 3 stasiun & deret ----------
let MAP2;
function renderStasiun() {
  MAP2 = L.map("map2").setView([-1.3, 141.5], 6);
  L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}", {attribution: "Basemap © Esri, GEBCO, NOAA", maxZoom: 13}).addTo(MAP2);
  L.rectangle([[-3, 138], [0, 141]], {color: "#0b6e99", weight: 1, fillOpacity: .05}).addTo(MAP2);
  DB.points.forEach(p => L.circleMarker([p.lat, p.lon], {radius: 7, color: "#0b6e99", fillColor: "#1f77b4", fillOpacity: .9}).addTo(MAP2)
    .bindTooltip(p.name).on("click", () => pointChart(p)));
  const st = DB.station;
  L.marker([st.lat, st.lon], {icon: L.divIcon({html: "◆", className: "", iconSize: [16, 16], iconAnchor: [8, 8]})}).addTo(MAP2)
    .bindTooltip(st.name);
  pointChart(DB.points[0]);
  const S = DB.series;
  Plotly.newPlot("coastts", [
    SP({x: S.time, y: S.sst, name: "SST pantai (°C)", line: {color: "#d62728"}}, 1),
    SP({x: S.time, y: S.sst_off, name: "SST lepas 150–300 km (°C)", line: {color: "#ff9896"}}, 1),
    SP({x: S.time, y: S.chl, name: "Chl pantai (mg/m³)", line: {color: "#2ca02c"}}, 2),
    SP({x: S.time, y: S.M_off, name: "M lintas pantai (m²/s)", type: "bar", marker: {color: "#1f77b4"}}, 3),
    SP({x: S.time, y: S.nino, name: "Niño3.4 (°C)", line: {color: "#444", dash: "dot"}}, 4)],
    LAY("Deret bulanan pita pantai Sarmi–Jayapura", {grid: {rows: 4, columns: 1, pattern: "independent"},
      yaxis: {title: "SST"}, yaxis2: {title: "Chl"}, yaxis3: {title: "M"}, yaxis4: {title: "Niño3.4"},
      xaxis2: {matches: "x"}, xaxis3: {matches: "x"}, xaxis4: {matches: "x"}, height: 560}), PL);
  // musiman
  const clim = arr => MON.map((_, m) => { const v = arr.filter((_, i) => +S.time[i].slice(5, 7) === m + 1 && arr[i] !== null); return v.reduce((a, b) => a + b, 0) / v.length; });
  Plotly.newPlot("seasonal", [
    SP({x: MON, y: clim(S.M_off), type: "bar", name: "M_off (m²/s)", marker: {color: "#1f77b4"}}, 1),
    SP({x: MON, y: clim(S.sst), name: "SST pantai", line: {color: "#d62728"}}, 2), SP({x: MON, y: clim(S.sst_off), name: "SST lepas", line: {color: "#ff9896"}}, 2),
    SP({x: MON, y: clim(S.chl), name: "Chl pantai", line: {color: "#2ca02c"}}, 3),
    SP({x: MON, y: clim(S.u_along), name: "arus sejajar pantai (cm/s, + ke ESE)", type: "bar", marker: {color: "#9467bd"}}, 4),
    SP({x: MON, y: clim(S.sla), name: "SLA pantai (cm)", line: {color: "#000"}}, 5)],
    LAY("Klimatologi 2015–2024", {grid: {rows: 5, columns: 1, pattern: "independent"}, height: 600,
      yaxis: {title: "M"}, yaxis2: {title: "SST"}, yaxis3: {title: "Chl"}, yaxis4: {title: "u (cm/s)"}, yaxis5: {title: "SLA"}}), PL);
  const LC = S.lagcorr;
  Plotly.newPlot("lagcorr", Object.entries(LC.r).map(([k, v]) => ({x: LC.lags, y: v, name: k, mode: "lines+markers"})),
    LAY("Korelasi anomali bulanan vs Niño3.4 (lag positif = Niño3.4 mendahului)", {xaxis: {title: "lag (bulan)"}, yaxis: {title: "r", range: [-1, 1]}}), PL);
  // stasiun pasut
  document.getElementById("st-note").innerHTML = `<p><b>${st.name}</b> (${fmt(Math.abs(st.lat), 2)}° LS, ${fmt(st.lon, 2)}° BT). ${st.note} Kelengkapan 2015–2024: ${fmt(st.completeness)}%. Bilangan Formzahl F = ${fmt(st.formzahl, 2)} → pasut campuran condong harian tunggal. Residu bulanan stasiun ini berkorelasi r = ${fmt(st.r_vs_sla_papua, 2)} dengan SLA altimetri pantai Papua (sinyal ENSO regional).</p>`;
  const H = st.hourly;
  Plotly.newPlot("st-hourly", [{x: H.time, y: H.obs, name: "observasi", line: {width: 1}}, {x: H.time, y: H.pred, name: "prediksi harmonik", line: {width: 1}},
    {x: H.time, y: H.resid, name: "residu", line: {width: 1, color: "#999"}}, {x: H.time, y: H.lowpass, name: "residu lolos-rendah 40 jam", line: {width: 2, color: "#000"}}],
    LAY("Mentah, prediksi, residu (Jan–Feb 2019)", {yaxis: {title: "m"}}), PL);
  Plotly.newPlot("st-spec", [{x: st.spectrum.cpd, y: st.spectrum.psd, mode: "lines"}],
    LAY("Spektrum Welch muka laut 2018", {xaxis: {title: "siklus/hari", type: "log"}, yaxis: {title: "PSD (m²/cpd)", type: "log"}}), PL);
  Plotly.newPlot("st-daily", [{x: st.daily.time, y: st.daily.resid, mode: "lines", line: {width: 1}}], LAY("Residu harian (cm)", {yaxis: {title: "cm"}}), PL);
  document.getElementById("st-cons").innerHTML = "<table><tr><th>Konstituen</th><th>Amplitudo (cm)</th><th>Fase g (°)</th></tr>" +
    st.constituents.map(c => `<tr><td>${c.name}</td><td class="num">${fmt(c.amp_cm, 2)}</td><td class="num">${fmt(c.phase, 1)}</td></tr>`).join("") + "</table>";
}
function pointChart(p) {
  const s = DB.point_series[p.id];
  Plotly.newPlot("ptchart", [SP({x: s.time, y: s.sst, name: "SST (°C)", line: {color: "#d62728"}}, 1),
    SP({x: s.time, y: s.chl, name: "Chl (mg/m³)", line: {color: "#2ca02c"}}, 2),
    SP({x: s.time, y: s.sla, name: "SLA (cm)", line: {color: "#000"}}, 3)],
    LAY(`${p.name} (${fmt(Math.abs(p.lat), 2)}° LS, ${fmt(p.lon, 2)}° BT)`, {grid: {rows: 3, columns: 1, pattern: "independent"}, height: 420,
      xaxis2: {matches: "x"}, xaxis3: {matches: "x"}, yaxis2: {type: "log"}}), PL);
}

// ---------- 4 prediksi ----------
function renderPrediksi() {
  const e = R.ekman_musim, rd = R.radius_deformasi, lz = R.lebar_zona_dingin, ke = R.kedalaman_ekman_m;
  const ap = R.arus_pantai_musim, ns = R.regresi_nino.SST_pantai.lag0;
  const ek = R.ekman_bulanan_klim, upm = MON.filter(m => ek[m].M_off_m2s > 0);
  const D = {
    f: [R.konstanta.f_2p5S, "Hitungan langsung 2Ω sin φ (tidak bergantung data)."],
    M_djf: [e["DJF (monsun barat laut)"].M_off_m2s, `Angin DJF ERA5 ${fmt(e["DJF (monsun barat laut)"].wind_speed_ms)} m/s dari ${fmt(e["DJF (monsun barat laut)"].wind_from_deg, 0)}°; τ dihitung dari |U|U per 6 jam sehingga lebih besar dari asumsi angin rata-rata.`],
    M_jja: [e["JJA (monsun tenggara)"].M_off_m2s, "Angin JJA lebih lemah dan tidak sejajar penuh dengan pantai, sehingga transpor ke darat lebih kecil dari prediksi."],
    musim: [`${MON[(MON.findIndex((m, i) => ek[m].M_off_m2s > 0 && ek[MON[(i + 11) % 12]].M_off_m2s <= 0))]}–${MON[(MON.findIndex((m, i) => ek[m].M_off_m2s > 0 && ek[MON[(i + 1) % 12]].M_off_m2s <= 0))]} (${upm.length} bulan), puncak ${MON.reduce((a, m) => ek[m].M_off_m2s > ek[a].M_off_m2s ? m : a)}`, "Sesuai: hanya angin dari barat laut yang memberi transpor ke laut di pantai yang menghadap NNE."],
    R: [rd.R_2p5S_km, `c dari GLORYS ${fmt(R.gelombang_internal.c_2lapis_ms, 2)} m/s (dua-lapis); versi Sturm–Liouville terpotong 541 m memberi ${fmt(rd.R_c1SL_km, 0)} km.`],
    lebar: [lz.lebar_efolding_km, "GAGAL: zona dingin jauh lebih sempit dari R. Lihat penjelasan di bawah."],
    DE: [ke.D_E_2p5S, `Teori tetap ${fmt(ke.D_E_2p5S, 0)} m, tetapi MLD GLORYS hanya ${fmt(Math.min(...Object.values(R.mld_klim_m)), 0)}–${fmt(Math.max(...Object.values(R.mld_klim_m)), 0)} m: A_z tipikal terlalu besar untuk lapisan permukaan yang sangat berlapis.`],
    arus: [ap["DJF (monsun barat laut)"] > 0 ? `ke tenggara, ${sgn(ap["DJF (monsun barat laut)"] * 100, 0)} cm/s` : "ke barat laut", `Sesuai. Pada JJA arus ${fmt(ap["JJA (monsun tenggara)"] * 100, 0)} cm/s (ke barat laut, NGCC).`],
    nino_sst: [`${sgn(ns.slope, 2)} °C/°C (r = ${fmt(ns.r, 2)})`, "Sesuai tanda. Termoklin mendangkal saat El Niño (lihat D20)."]
  };
  const rows = PRED.baris.map(b => {
    const [val, why] = D[b.key];
    const num = typeof val === "number" && typeof b.prediksi === "number";
    const f = x => typeof x === "number" ? (Math.abs(x) < 1e-3 ? x.toExponential(2) : fmt(x, Math.abs(x) >= 10 ? 0 : 2)) : x;
    const diff = num ? (Math.abs(val) < 1e-3 ? "0" : sgn(val - b.prediksi, Math.abs(val) >= 10 ? 0 : 2)) : "–";
    return `<tr><td>${b.besaran}</td><td class="num">${f(b.prediksi)}</td><td class="num">${f(val)}</td><td class="num">${diff}</td><td>${b.satuan}</td><td>${why}</td></tr>`;
  }).join("");
  document.getElementById("predtable").innerHTML = `<table><tr><th>Besaran</th><th>Prediksi B1</th><th>Dari data</th><th>Selisih</th><th>Satuan</th><th>Penjelasan</th></tr>${rows}</table>
    <p class="small">Asumsi B1: U₁₀ = ${PRED.asumsi.U10_ms} m/s, τ = ${PRED.asumsi.tau_Nm2} N/m², c = ${PRED.asumsi.c_ms} m/s, A_z = ${PRED.asumsi.Az_m2s} m²/s.</p>`;
  document.getElementById("gagal").innerHTML = `
  <p>Teori Ekman–Kelvin klasik (bidang-f) memprediksi zona upwelling selebar orde R ≈ ${fmt(rd.R_2p5S_km, 0)} km. Citra SST menunjukkan zona dingin hanya ≈ ${fmt(lz.lebar_efolding_km, 0)} km. Alasannya:</p>
  <p>1. R lebih besar dari jarak lokasi ke ekuator (${fmt(rd.jarak_2p5S_ke_ekuator_km, 0)} km). Di dalam pita ini f berubah dari ${R.konstanta.f_2p5S.toExponential(1)} s⁻¹ ke nol, jadi f tidak bisa dianggap konstan; skala yang relevan adalah radius ekuatorial √(c/β) = ${fmt(rd.R_eq_km, 0)} km dan gelombang ekuatorial.</p>
  <p>2. Lapisan Ekman teoritis (~${fmt(ke.D_E_2p5S, 0)} m; ${fmt(ke.D_E_1S, 0)} m di 1° LS) setebal termoklin (D20 ≈ ${fmt(R.gelombang_internal.H1_D20_m, 0)} m), sedangkan lapisan campuran hanya 12–17 m. Upwelling terjadi pada lapisan tipis di atas paparan yang sangat sempit (3–25 km ke isobat 200 m) dan lereng curam.</p>
  <p>3. Arus pantai NGCC yang kuat dan berbalik arah membawa air secara horizontal; keseimbangan 2-D angin ↔ Ekman tidak lengkap. Ekman pumping (w_E dari curl τ/f) juga positif pada Des–Feb sehingga menambah pendinginan di lepas pantai.</p>
  <p>4. Di |φ| < 0,5° rumus M = τ/(ρf) menuju tak hingga dan waktu spin-up 2π/|f| melebihi sebulan: di situlah klaim “Coriolis hampir nol” benar, tetapi pantai Sarmi–Jayapura berada di 1,5–2,6° LS.</p>`;
  const B = R.budget_panas_C_per_bulan;
  Plotly.newPlot("budget", [{x: MON, y: MON.map(m => B[m].Qnet), name: "pemanasan oleh Q_net", type: "bar", marker: {color: "#ff7f0e"}},
    {x: MON, y: MON.map(m => B[m].residu_laut), name: "residu (proses laut)", type: "bar", marker: {color: "#1f77b4"}},
    {x: MON, y: MON.map(m => B[m].dSST_dt), name: "dSST/dt terukur", mode: "lines+markers", line: {color: "#000"}}],
    LAY("Budget panas lapisan campuran (°C/bulan)", {barmode: "relative", yaxis: {title: "°C/bulan"}}), PL);
  document.getElementById("budget-note").innerHTML = `<p>Q_net ERA5 (ssr + str + slhf + sshf) dibagi ρc_p·MLD GLORYS. Pada Jan–Feb laut menerima ≈ ${fmt(R.Qnet_klim_Wm2.Jan, 0)} W/m² tetapi SST pantai turun, sehingga ≈ ${fmt(B.Jan.residu_laut)} °C/bulan harus dibuang oleh proses laut (adveksi vertikal, entrainment, adveksi horizontal).</p><p>Batasan: penetrasi radiasi surya di bawah MLD tipis tidak dikoreksi, sehingga suku Q_net dan residu sama-sama terlalu besar. Yang bermakna adalah tanda dan siklusnya, bukan nilai mutlaknya.</p>`;
}

// ---------- 5 klaim ----------
function renderKlaim() {
  const djf = R.ekman_musim["DJF (monsun barat laut)"], dT = R.sst_beda_pantai_minus_lepas, chl = R.chl_pantai_klim_mgm3, sla = R.sla_pantai_klim_cm;
  document.getElementById("verdict").innerHTML = `<span class="badge">SALAH</span> Klaim hanya benar tepat di sekitar ekuator (|φ| &lt; ~0,5°). Di pantai Sarmi–Jayapura (1,5–2,6° LS) gaya Coriolis kecil tetapi tidak nol, dan justru karena f kecil transpor Ekman per satuan tegangan angin menjadi besar.`;
  const ev = [
    ["Teori: f kecil → M besar", `f(2,5° LS) = ${R.konstanta.f_2p5S.toExponential(2)} s⁻¹, sekitar 1/5 nilai di 12° LS. Karena M = τ/(ρ|f|), angin yang sama menghasilkan transpor 5× lebih besar. Coba di kalkulator.`, "kalkulator"],
    ["Angin & SST", `DJF: transpor Ekman ${sgn(djf.M_off_m2s)} m²/s menjauhi pantai (${fmt(djf.M_off_per100km_Sv, 2)} Sv per 100 km). Bersamaan, SST pantai ${fmt(Math.abs(dT.Feb), 2)} °C lebih dingin dari laut lepas pada Februari.`, "peta"],
    ["Klorofil & muka laut", `Klorofil pantai Feb ${fmt(chl.Feb, 2)} mg/m³ vs Agu ${fmt(chl.Agu, 2)} mg/m³ (${fmt(chl.Feb / chl.Agu)}×). SLA pantai terendah pada Feb (${fmt(sla.Feb)} cm), ciri air terdorong menjauhi pantai.`, "stasiun"]];
  document.getElementById("evidence").innerHTML = ev.map(([h, t, tab]) => `<div class="card"><h3>${h}</h3><p>${t}</p><a onclick="showTab('${tab}')">Lihat bukti →</a></div>`).join("");
  const lat = Array.from({length: 40}, (_, i) => 0.25 + i * 0.25);
  const tau = R.ekman_musim["DJF (monsun barat laut)"].tau_along;
  const M = lat.map(l => tau / (1025 * 2 * 7.2921e-5 * Math.sin(l * Math.PI / 180)));
  Plotly.newPlot("klaim-chart", [{x: lat, y: M, mode: "lines", name: "M = τ/(ρ|f|)"}],
    LAY(`Transpor Ekman untuk τ DJF terukur (${fmt(tau, 3)} N/m²) terhadap lintang`, {xaxis: {title: "lintang (°)"}, yaxis: {title: "M (m²/s)", type: "log"},
      shapes: [{type: "rect", x0: 1.5, x1: 2.6, y0: 0, y1: 1, yref: "paper", fillcolor: "#1f77b4", opacity: .15, line: {width: 0}},
               {type: "rect", x0: 0, x1: .5, y0: 0, y1: 1, yref: "paper", fillcolor: "#d62728", opacity: .12, line: {width: 0}}],
      annotations: [{x: 2.05, y: .95, yref: "paper", text: "Sarmi–Jayapura", showarrow: false}, {x: .25, y: .95, yref: "paper", text: "teori runtuh", showarrow: false}]}), PL);
}

// ---------- 6 kalkulator ----------
function renderKalkulator() {
  const djf = R.ekman_musim["DJF (monsun barat laut)"], gi = R.gelombang_internal;
  const P = [
    ["U", "Kecepatan angin U₁₀ (m/s)", 0, 15, .1, djf.wind_speed_ms],
    ["dir", "Arah datang angin (°, 0 = utara)", 0, 359, 1, djf.wind_from_deg],
    ["lat", "Lintang (° LS)", .1, 12, .1, 2.5],
    ["coast", "Azimut garis pantai, laut di kiri (°)", 0, 359, 1, R.sumbu_pantai.along_bearing_deg],
    ["H1", "Tebal lapisan atas H₁ (m)", 30, 300, 1, gi.H1_D20_m],
    ["gp", "g′ (m/s²)", .005, .08, .001, gi.gprime],
    ["band", "Lebar pita upwelling (km)", 5, 200, 1, 30]];
  document.getElementById("calc-in").innerHTML = P.map(([k, l, mi, ma, st, v]) =>
    `<label>${l}<input type="number" id="n_${k}" value="${(+v).toFixed(st < 1 ? 3 : 0)}" step="${st}"><input type="range" id="r_${k}" min="${mi}" max="${ma}" step="${st}" value="${v}"></label>`).join("");
  P.forEach(([k]) => { const n = document.getElementById("n_" + k), r = document.getElementById("r_" + k);
    n.oninput = () => { r.value = n.value; calc(); }; r.oninput = () => { n.value = r.value; calc(); }; });
  calc();
}
function calc() {
  const g = k => +document.getElementById("n_" + k).value;
  const U = g("U"), dir = g("dir") * Math.PI / 180, lat = -g("lat"), coast = g("coast") * Math.PI / 180;
  const u = -U * Math.sin(dir), v = -U * Math.cos(dir);
  const tx = 1.22 * 1.3e-3 * U * u, ty = 1.22 * 1.3e-3 * U * v;
  const f = 2 * 7.2921e-5 * Math.sin(lat * Math.PI / 180), beta = 2 * 7.2921e-5 * Math.cos(lat * Math.PI / 180) / 6.371e6;
  const ea = [Math.sin(coast), Math.cos(coast)];
  // laut di kiri arah azimut: offshore = rotasi 90° berlawanan jarum jam dari arah sejajar
  const eoff = [-ea[1], ea[0]];
  const Mx = ty / (1025 * f), My = -tx / (1025 * f);
  const Moff = Mx * eoff[0] + My * eoff[1];
  const tal = tx * ea[0] + ty * ea[1];
  const w = Moff / (g("band") * 1e3) * 86400;
  const H1 = g("H1"), c = Math.sqrt(g("gp") * H1 * 4000 / (H1 + 4000));
  const Rk = c / Math.abs(f) / 1e3, Req = Math.sqrt(c / beta) / 1e3, DE = Math.PI * Math.sqrt(2 * 0.01 / Math.abs(f));
  document.getElementById("calc-out").innerHTML = [
    [`${sgn(Moff, 2)} m²/s`, Moff > 0 ? "transpor Ekman MENJAUHI pantai → upwelling" : "transpor Ekman MENUJU pantai → downwelling"],
    [`${sgn(w, 1)} m/hari`, "kecepatan vertikal rata-rata di pita pantai"],
    [`${fmt(Rk, 0)} km`, `R = c/|f| (c = ${fmt(c, 2)} m/s); R_eq = ${fmt(Req, 0)} km`],
    [`${fmt(DE, 0)} m`, `kedalaman Ekman; τ sejajar pantai ${sgn(tal, 3)} N/m²`]].map(([b, s]) => `<div class="kpi"><b>${b}</b><span>${s}</span></div>`).join("") +
    (Rk > Math.abs(lat) * 111 ? `<div class="kpi" style="grid-column:1/3"><span class="bad">R lebih besar dari jarak ke ekuator (${fmt(Math.abs(lat) * 111, 0)} km): teori bidang-f tidak berlaku.</span></div>` : "");
  const lats = Array.from({length: 48}, (_, i) => 0.25 + i * 0.25);
  Plotly.react("calc-chart", [{x: lats, y: lats.map(l => Math.abs(Moff * f / (2 * 7.2921e-5 * Math.sin(-l * Math.PI / 180)))), name: "|M| pada lintang lain", mode: "lines"},
    {x: [Math.abs(lat)], y: [Math.abs(Moff)], mode: "markers", marker: {size: 12, color: "red"}, name: "pilihan"}],
    LAY("|M| untuk angin yang sama di lintang berbeda", {xaxis: {title: "lintang (°)"}, yaxis: {title: "|M| (m²/s)", type: "log"}}), PL);
}

// ---------- 7 skenario ----------
function renderSkenario() {
  const rg = R.regresi_nino, S = DB.series, N = 2.5;
  const at = t => S.time.indexOf(t);
  const climOf = (arr, m) => { const v = arr.filter((x, i) => +S.time[i].slice(5, 7) === m && x !== null); return v.reduce((a, b) => a + b, 0) / v.length; };
  const i16 = at("2016-02"), i21 = at("2021-02");
  const pr = {sst: rg.SST_pantai.lag0.slope * N, sla: rg.SLA_pantai.nilai_terbaik.slope * N, d20: rg.D20.nilai_terbaik.slope * N,
              chl: (Math.pow(10, rg.log10Chl_pantai.lag0.slope * N) - 1) * 100};
  document.getElementById("sken").innerHTML = `
  <p class="small">Skenario resmi H8 belum diberikan dosen. Bagian ini memakai skenario contoh dan akan diganti dengan kerangka yang sama setelah H8.</p>
  <p><b>Skenario contoh: “Bagaimana jika El Niño kuat (Niño3.4 = +${fmt(N)} °C, seperti 2015/16) terjadi pada musim barat? Apakah musim ikan lebih baik atau lebih buruk?”</b></p>
  <p>Dengan regresi anomali bulanan 2015–2024 (tab 3), El Niño sebesar itu memberi: SST pantai ${sgn(pr.sst, 2)} °C, SLA pantai ${sgn(pr.sla, 1)} cm (lag ${rg.SLA_pantai.terbaik.replace("lag", "")} bulan), termoklin D20 ${sgn(pr.d20, 0)} m (lag ${rg.D20.terbaik.replace("lag", "")} bulan), dan klorofil ${sgn(pr.chl, 0)}%.</p>
  <p>Cek dengan data: Februari 2016 (Niño3.4 = ${fmt(S.nino[i16], 2)}) vs Februari 2021 (La Niña, ${fmt(S.nino[i21], 2)}): SST pantai ${fmt(S.sst[i16], 2)} vs ${fmt(S.sst[i21], 2)} °C (klimatologi Feb ${fmt(climOf(S.sst, 2), 2)} °C); klorofil ${fmt(S.chl[i16], 2)} vs ${fmt(S.chl[i21], 2)} mg/m³ (klimatologi ${fmt(climOf(S.chl, 2), 2)}).</p>
  <p><b>Jawaban:</b> Regresi memberi arah yang jelas untuk muka laut dan termoklin (El Niño menurunkan SLA dan mendangkalkan termoklin), tetapi efeknya pada musim upwelling kecil: SST pantai hanya ${sgn(pr.sst, 2)} °C dan hubungan klorofil–Niño3.4 lemah (r = ${fmt(rg.log10Chl_pantai.lag0.r, 2)}). Contoh nyata Feb 2016 vs Feb 2021 berbeda ${sgn(S.sst[i16] - S.sst[i21], 2)} °C (SST) dan ${sgn(S.chl[i16] - S.chl[i21], 2)} mg/m³ (Chl). Jadi musim ikan tetap ditentukan angin monsun lokal; ENSO hanya penyesuai kecil yang perlu dipantau, bukan penentu utama.</p>`;
  Plotly.newPlot("sken-chart", [{x: S.time, y: S.sst.map((v, i) => v - climOf(S.sst, +S.time[i].slice(5, 7))), name: "anomali SST pantai (°C)"},
    {x: S.time, y: S.nino, name: "Niño3.4 (°C)", yaxis: "y2", line: {dash: "dot", color: "#444"}}],
    LAY("Anomali SST pantai vs Niño3.4", {yaxis: {title: "°C"}, yaxis2: {title: "Niño3.4", overlaying: "y", side: "right"}}), PL);
}

// ---------- 8 metode ----------
function renderMetode() {
  const rows = [
    ["D1", "UHSLC Fast Delivery #400 (h400.nc jam, d400.nc harian)", "FD/RQ hibrida", "Lombrum 2,04° LS 147,38° BT (Jayapura tidak ada di data)", "2015–2024", "2026-12-02"],
    ["D3", "SEALEVEL_GLO_PHY_L4_MY_008_047 · cmems_obs-sl_glo_phy-ssh_my_allsat-demo-l4-duacs-0.125deg_P1D", "DUACS DT", "138–141° BT, 0–3° LS", "2015-01-01 – 2024-11-19 harian", "2026-12-06"],
    ["D4", "SST_GLO_SST_L4_REP_OBSERVATIONS_010_011 · METOFFICE-GLO-SST-L4-REP-OBS-SST", "OSTIA 202003", "138–141° BT, 0–3° LS (0,05°)", "2015–2024 harian", "2026-12-06"],
    ["D5", "OCEANCOLOUR_GLO_BGC_L4_MY_009_104 · cmems_obs-oc_glo_bgc-plankton_my_l4-multi-4km_P1M", "202611", "138–141° BT, 0–3° LS (4 km)", "2015–2024 bulanan", "2026-12-06"],
    ["D6", "GLOBAL_MULTIYEAR_PHY_001_030 · cmems_mod_glo_phy_my_0.083deg_P1M-m (uo, vo, thetao, so, mlotst)", "GLORYS12V1 202311", "138–141° BT, 0–3° LS, 0–541 m", "2015–2024 bulanan", "2026-12-06"],
    ["D7", "ERA5 single levels (u10, v10, msl, ssr, str, slhf, sshf), GRIB", "ERA5", "138–141° BT, 0–3° LS (0,25°)", "2015–2024, 6-jam", "2026-12-06"],
    ["D8", "GEBCO_2026 Grid", "2026", "138–141° BT, 0–3° LS", "–", "2026-12-06"],
    ["D10", "NOAA PSL Niño3.4 (HadISST) nino34.long.anom", "–", "5° LU–5° LS, 170–120° BB", "2015–2024 bulanan", "2026-12-06"]];
  const notused = [["h400.csv, d400.csv", "duplikat isi .nc"], ["dmi.had.long.csv, dmieast.had.long.csv", "kartu hanya meminta Niño3.4; lokasi di sisi Pasifik"],
    ["GEBCO .tif dan PDF dokumentasi", "duplikat/bukan data"], ["msl ERA5", "tidak dibutuhkan di hitungan wajib (inverse barometer tidak dibahas karena stasiun bukan di lokasi)"]];
  document.getElementById("met").innerHTML = `
  <h2>Dataset</h2><table><tr><th>Kode</th><th>Produk / ID</th><th>Versi</th><th>Domain</th><th>Periode</th><th>Diunduh</th></tr>
  ${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join("")}</tr>`).join("")}</table>
  <h3>Data yang diunduh tetapi tidak dipakai</h3><ul>${notused.map(([a, b]) => `<li><b>${a}</b>: ${b}</li>`).join("")}</ul>
  <h2>Langkah pengolahan</h2><ol>
  <li>Garis pantai rata-rata dari GEBCO (tepi daratan per 0,1° bujur, regresi linier): azimut ${fmt(R.sumbu_pantai.along_bearing_deg)}°, laut ke ${fmt(R.sumbu_pantai.offshore_bearing_deg)}°. Pita pantai ditentukan dari jarak tegak lurus garis ini.</li>
  <li>ERA5 6-jam: τ = ρₐC_d|U|U (ρₐ = 1,22 kg/m³, C_d = 1,3×10⁻³), rata-rata bulanan di pita 10–90 km (${R.era5_titik_pantai} titik grid). Transpor Ekman M = k×τ/(ρ₀f), f di 2,5° LS; komponen tegak lurus pantai, + = ke laut. w_E = ∇×(τ/ρ₀f) dengan f(y).</li>
  <li>OSTIA harian → bulanan; klimatologi, anomali musiman; profil lintas pantai per bin 10 km; lebar zona dingin = jarak e-folding kontras SST terhadap rata-rata 230–300 km pada bulan kontras terbesar.</li>
  <li>GLORYS: arus rata-rata 0–50 m diproyeksikan ke sumbu pantai (5–60 km); MLD (mlotst); D20; N² dari densitas EOS-80 profil rata-rata 60–200 km; c dua-lapis (H₂ = 4000 m) dan mode-1 Sturm–Liouville (dasar 541 m).</li>
  <li>Klorofil dalam log10; regresi kuadrat terkecil anomali bulanan (klimatologi dibuang) terhadap Niño3.4 dengan lag −6 s.d. 12 bulan.</li>
  <li>Pasut: despike (5×MAD), UTide OLS 12 konstituen, residu, filter Butterworth lolos-rendah 40 jam, spektrum Welch.</li>
  <li>Budget panas: Q_net = ssr+str+slhf+sshf (akumulasi per jam ÷ 3600 s), dT/dt = Q_net/(ρc_p MLD).</li></ol>
  <h2>Keterbatasan</h2><ul>
  <li>Stasiun pasut di data adalah Lombrum (PNG, ±700 km di timur), bukan Jayapura; sinyal pantai Papua dari altimetri.</li>
  <li>GLORYS bulanan dan hanya sampai 541 m: c₁ Sturm–Liouville adalah batas bawah.</li>
  <li>ERA5 0,25° tercampur darat di pita pantai; Chl L4 terisi celah awan; altimetri kurang akurat &lt; 20 km dari pantai.</li>
  <li>Budget panas tidak mengoreksi penetrasi radiasi surya dan mengabaikan adveksi horizontal.</li></ul>
  <h2>Repositori dan reprodusibilitas</h2>
  <p>Skrip: <code>scripts/s1_small.py</code> (pasut, Chl, Niño3.4, GEBCO) → <code>scripts/s2_main.py</code> (ERA5, OSTIA, GLORYS, SLA) → <code>scripts/s4_dashboard_data.py</code> (berkas dashboard). Data mentah tidak disimpan di repositori (ukuran); ID produk dan domain di atas cukup untuk mengunduh ulang.</p>
  <p>Dokumen: <a href="https://github.com/gellangbumi2004-byte/ospan-k6-papua-utara/blob/main/laporan/Ringkasan_Teknis_K6_Papua_Utara.pdf" target="_blank">Ringkasan teknis (PDF)</a> · <a href="https://github.com/gellangbumi2004-byte/ospan-k6-papua-utara/blob/main/laporan/Panduan_Membaca_Dashboard_K6.pdf" target="_blank">Panduan membaca dashboard (PDF)</a> · <a href="https://github.com/gellangbumi2004-byte/ospan-k6-papua-utara/blob/main/laporan/Penjelasan_Angka_Peta_Grafik_Dashboard_K6.pdf" target="_blank">Penjelasan angka, peta, dan grafik (PDF)</a> · <a href="https://github.com/gellangbumi2004-byte/ospan-k6-papua-utara" target="_blank">Repositori</a></p>
  <h2>Anggota dan pembagian kerja</h2><table><tr><th>No.</th><th>Nama</th><th>NIM</th><th>Tugas</th></tr>
  ${ANGGOTA.map(([nm, nim, tg], i) => `<tr><td>${i + 1}</td><td>${nm}</td><td>${nim}</td><td>${tg}</td></tr>`).join("")}</table>`;
}
const ANGGOTA = [
  ["Raditya Ramadhan", "12923009", "Unduh dan kendali mutu semua data; pasut Lombrum (D1): UTide, residu, spektrum; batimetri GEBCO (D8) dan garis pantai"],
  ["Yusuf Ahmad Rayhan", "12924018", "Angin ERA5 (D7): tegangan angin, transpor Ekman, Ekman pumping, budget panas; prediksi B1; tab 6 Bagaimana jika"],
  ["Manuel Partogi Siagian", "12924037", "SST OSTIA (D4) dan klorofil (D5): klimatologi, kontras pantai–lepas, lebar zona dingin; tab 2 Peta"],
  ["Gellang Shaka Bumi", "12924047", "GLORYS (D6): arus pantai, MLD, D20, N², radius deformasi R; integrasi dashboard dan GitHub; ringkasan teknis"],
  ["Keenandyo Adelghassan Xavier", "12924053", "Muka laut DUACS (D3) dan Niño3.4 (D10): regresi dan lag-korelasi; tab 5 Uji klaim; tab 7 Skenario H8"]];

const RENDER = {ringkasan: renderRingkasan, peta: renderPeta, stasiun: renderStasiun, prediksi: renderPrediksi,
                klaim: renderKlaim, kalkulator: renderKalkulator, skenario: renderSkenario, metode: renderMetode};

Promise.all([fetch("data/dashboard.json").then(r => r.json()), fetch("data/prediksi_b1.json").then(r => r.json())]).then(([d, p]) => {
  DB = d; PRED = p; R = d.results;
  document.getElementById("gen").textContent = "data/dashboard.json (" + d.generated + ")";
  const start = (location.hash || "#ringkasan").slice(1);
  showTab(RENDER[start] ? start : "ringkasan");
  window.addEventListener("hashchange", () => { const h = location.hash.slice(1); if (RENDER[h]) showTab(h); });
});

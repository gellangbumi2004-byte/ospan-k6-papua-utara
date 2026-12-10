"""Penjelasan setiap angka, peta, dan grafik dashboard K6: asal data dan cara hitung (docx -> pdf).
Semua angka dibaca dari docs/data/dashboard.json dan prediksi_b1.json (sama dengan yang dibaca dashboard).
Pemakaian: python s6_penjelasan.py <folder_docs_data> <folder_screenshot> <berkas_docx_keluaran>
"""
import sys, json, math
import numpy as np
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DD, SH, OUTF = sys.argv[1:4]
DB = json.load(open(f"{DD}/dashboard.json")); PRED = json.load(open(f"{DD}/prediksi_b1.json"))
R = DB["results"]; S = DB["series"]; ST = DB["station"]
MON = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]

def n(x, d=1):
    if x is None or (isinstance(x, float) and not math.isfinite(x)): return "–"
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s
def sg(x, d=1): return ("+" if x > 0 else "") + n(x, d)

djf = R["ekman_musim"]["DJF (monsun barat laut)"]; jja = R["ekman_musim"]["JJA (monsun tenggara)"]
ek = R["ekman_bulanan_klim"]; chl = R["chl_pantai_klim_mgm3"]; dT = R["sst_beda_pantai_minus_lepas"]
rd = R["radius_deformasi"]; lz = R["lebar_zona_dingin"]; gi = R["gelombang_internal"]; ke = R["kedalaman_ekman_m"]
rg = R["regresi_nino"]; ap = R["arus_pantai_musim"]; sla = R["sla_pantai_klim_cm"]; B = R["budget_panas_C_per_bulan"]
f0 = R["konstanta"]["f_2p5S"]
upm = [m for m in MON if ek[m]["M_off_m2s"] > 0]
_pos = [ek[m]["M_off_m2s"] > 0 for m in MON]
UP0 = MON[[i for i in range(12) if _pos[i] and not _pos[i-1]][0]]
UP1 = MON[[i for i in range(12) if _pos[i] and not _pos[(i+1) % 12]][0]]

# nilai yang dihitung di browser (diulang di sini dengan rumus yang sama)
def clim_js(arr, m):
    v = [x for x, t in zip(arr, S["time"]) if int(t[5:7]) == m and x is not None]
    return sum(v) / len(v)
chl_feb_js = clim_js(S["chl"], 2)
i16, i21 = S["time"].index("2016-02"), S["time"].index("2021-02")
N = 2.5
pr = dict(sst=rg["SST_pantai"]["lag0"]["slope"] * N, sla=rg["SLA_pantai"]["nilai_terbaik"]["slope"] * N,
          d20=rg["D20"]["nilai_terbaik"]["slope"] * N, chl=(10 ** (rg["log10Chl_pantai"]["lag0"]["slope"] * N) - 1) * 100)
LC = S["lagcorr"]
def best_lag(k):
    v = np.array([np.nan if x is None else x for x in LC["r"][k]]); i = int(np.nanargmax(np.abs(v)))
    return LC["lags"][i], v[i], v[LC["lags"].index(0)]

# ---------------- dokumen ----------------
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(4)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.8)

def H(t, l=1): doc.add_heading(t, level=l)
def P(t, b=False, i=False, size=None):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = b; r.italic = i
    if size: r.font.size = Pt(size)
    return p
def BL(t, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead: p.add_run(lead).bold = True
    p.add_run(t); return p
def IMG(fn, w=12, cap=None):
    doc.add_picture(f"{SH}/{fn}", width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if cap:
        c = doc.add_paragraph(cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.runs[0].italic = True; c.runs[0].font.size = Pt(8.5)
def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tcPr.append(sh)
W4 = [Cm(3.0), Cm(3.9), Cm(3.6), Cm(6.5)]
def TABLE(rows, head=("Elemen di dashboard", "Nilai dan artinya", "Asal data", "Cara menghitung"), widths=W4):
    t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"; t.autofit = False
    for j, h in enumerate(head):
        c = t.rows[0].cells[j]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8.5)
        shade(c, "D9E2F3")
    for row in rows:
        cells = t.add_row().cells
        for j, txt in enumerate(row):
            cells[j].text = ""; p = cells[j].paragraphs[0]
            r = p.add_run(txt); r.font.size = Pt(8.5)
            if j == 0: r.bold = True
    for j, col in enumerate(t.columns): col.width = widths[j]
    for row in t.rows:
        for j, c in enumerate(row.cells): c.width = widths[j]
    doc.add_paragraph()

# ================= Judul =================
doc.add_heading("Penjelasan Angka, Peta, dan Grafik Dashboard", 0)
P("Kelompok 6 · Pantai utara Papua (Sarmi–Jayapura): upwelling dekat ekuator? · Data 2015–2024", b=True)
P("Anggota: Raditya Ramadhan (12923009), Yusuf Ahmad Rayhan (12924018), Manuel Partogi Siagian (12924037), Gellang Shaka Bumi (12924047), Keenandyo Adelghassan Xavier (12924053)", i=True)
P("Dashboard: https://gellangbumi2004-byte.github.io/ospan-k6-papua-utara/  ·  Kode: folder scripts/ di repositori yang sama", i=True)
P(f"Dokumen ini menjelaskan setiap elemen yang tampil di dashboard: apa artinya, dari dataset mana asalnya, dan bagaimana angkanya dihitung. "
  f"Semua angka di dokumen ini dibaca dari berkas yang sama dengan yang dibaca dashboard (docs/data/dashboard.json, dibuat {DB['generated']}), "
  "jadi nilainya identik. Rujukan skrip ditulis seperti s2_main.py; nama di dalamnya (mis. ekman_musim) adalah kunci di hasil_lengkap.json.")

# ================= 1. Dataset =================
H("1. Dataset yang dipakai")
TABLE([
    ["D1 Pasut", "Muka laut jam-an stasiun UHSLC #400 Lombrum (P. Manus, PNG, 2,04° LS 147,38° BT)", "UHSLC Fast Delivery, berkas h400.nc / d400.nc di Drive", "Stasiun Jayapura tidak ada di data kelompok, jadi Lombrum dipakai sebagai pembanding regional (±700 km di timur)."],
    ["D3 SLA", "Anomali muka laut (sla), grid 0,125°, harian 2015-01-01 s.d. 2024-11-19", "CMEMS SEALEVEL_GLO_PHY_L4_MY_008_047 (DUACS, cmems_obs-sl_glo_phy-ssh_my_allsat-demo-l4-duacs-0.125deg_P1D)", "Dirata-rata jadi bulanan; Nov 2024 dibuang karena hanya 19 hari."],
    ["D4 SST", "Suhu permukaan laut analysed_sst, 0,05°, harian", "CMEMS SST_GLO_SST_L4_REP_OBSERVATIONS_010_011 (OSTIA)", "Kelvin − 273,15 → °C, lalu rata-rata bulanan."],
    ["D5 Klorofil", "CHL, 4 km, bulanan 2015-01 s.d. 2024-12, domain 138–141° BT, 0–3° LS", "CMEMS OCEANCOLOUR_GLO_BGC_L4_MY_009_104 (cmems_obs-oc_glo_bgc-plankton_my_l4-multi-4km_P1M)", "Dianalisis dalam log10 karena sebarannya sangat miring."],
    ["D6 GLORYS", "uo, vo, thetao, so, mlotst; 1/12°, bulanan, kedalaman 0–541 m", "CMEMS GLOBAL_MULTIYEAR_PHY_001_030 (GLORYS12V1, P1M-m)", "Model reanalisis; dipakai untuk arus, MLD, D20, densitas dan N²."],
    ["D7 ERA5", "u10, v10 (angin 10 m); ssr, str, slhf, sshf (fluks panas); grid 0,25°", "ECMWF ERA5 single levels, GRIB 2015-2019 dan 2020-2024", "Fluks berupa akumulasi per jam (J/m²) → dibagi 3600 s jadi W/m²."],
    ["D8 GEBCO", "Elevasi/batimetri, domain 138–141° BT, 0–3° LS", "GEBCO_2026 Grid", "Untuk garis pantai, jarak dari pantai, isobat 200 m."],
    ["D10 Niño3.4", "Anomali SST Niño3.4 bulanan (5° LU–5° LS, 170–120° BB)", "NOAA PSL nino34.long.anom (HadISST)", "Nilai < −90 (kode kosong) dibuang; dipotong 2015–2024."],
], head=("Kode", "Isi", "Produk / sumber", "Catatan pemakaian"))
P("Diunduh tetapi tidak dipakai: h400.csv dan d400.csv (isi sama dengan .nc), indeks DMI (kartu kasus hanya meminta Niño3.4), "
  "msl ERA5 (tidak dibutuhkan hitungan wajib), GEBCO .tif dan PDF dokumentasi.", size=9.5)

# ================= 2. Definisi bersama =================
H("2. Definisi yang dipakai berulang")
BL(f" Untuk setiap bujur 138,2–140,8° BT (langkah 0,1°) diambil lintang daratan (elevasi > 0) paling utara di GEBCO, lalu ditarik garis lurus "
   f"lintang = a·bujur + b (regresi linier). Kemiringan a = {n(R['coast_fit']['slope_dlat_dlon'], 2)}, sehingga garis pantai mengarah ke azimut "
   f"{n(R['sumbu_pantai']['along_bearing_deg'])}° (ESE) dan arah ke laut tegak lurus pantai {n(R['sumbu_pantai']['offshore_bearing_deg'])}° (NNE). [s1_small.py, s2_main.py: sumbu_pantai]",
   "Garis pantai rata-rata.")
BL(" d = (lintang − lintang garis pantai pada bujur itu) × 111 km × cos θ, dengan θ sudut garis pantai dari arah timur. "
   "Positif = di laut. [s2_main.py: dist_from_coast_km]", "Jarak dari pantai.")
BL(" Semua rata-rata 'pantai' dan 'lepas' diambil antara bujur 138,3–140,8° BT dengan rentang jarak berikut: SST dan klorofil pantai 3–50 km; "
   "SST lepas 150–300 km; angin/Ekman ERA5 10–90 km (" + str(R["era5_titik_pantai"]) + " titik grid, karena grid 0,25° di dekat pantai tercampur darat); "
   "arus, MLD, D20 GLORYS dan SLA 5–60 km; profil densitas untuk N² 60–200 km; Ekman pumping lepas pantai 100–300 km. [s2_main.py: coastal_mask]", "Pita pantai dan lepas pantai.")
BL(" rata-rata semua Januari 2015–2024, semua Februari, dst. (12 nilai).", "Klimatologi bulanan:")
BL(" klimatologi bulan itu dikurangi rata-rata 12 bulan klimatologi (menunjukkan pola musim).", "Anomali musiman:")
BL(" nilai bulan tertentu dikurangi klimatologi bulan kalender yang sama (membuang siklus musim, menyisakan variasi antartahun).", "Anomali bulanan:")
BL(" DJF = Des–Jan–Feb (monsun barat laut), MAM = Mar–Mei (peralihan I), JJA = Jun–Agu (monsun tenggara), SON = Sep–Nov (peralihan II).", "Musim:")
BL(" klorofil dirata-rata dalam log10 lalu dikembalikan dengan 10^x (rata-rata geometrik), karena beberapa piksel sangat tinggi akan mendominasi rata-rata biasa.", "Klorofil:")
BL(f" f = 2Ω sin φ dengan Ω = 7,2921×10⁻⁵ s⁻¹ dan φ = −2,5° (tengah pantai kasus) → f = {f0:.3e} s⁻¹; β = 2Ω cos φ / a (a = 6.371 km) = {R['konstanta']['beta']:.3e} m⁻¹s⁻¹.", "Parameter Coriolis:")
BL(" ρ_air = 1025 kg/m³, ρ_udara = 1,22 kg/m³, C_d = 1,3×10⁻³, g = 9,81 m/s², c_p = 3990 J/(kg·K), A_z = 0,01 m²/s.", "Konstanta lain:")

H("Rantai perhitungan inti (dipakai di banyak tab)", 2)
P("(1) Tegangan angin per langkah waktu ERA5: τ = ρₐ C_d |U| U (komponen τx, τy). (2) Rata-rata bulanan τ di pita 10–90 km. "
  "(3) Transpor Ekman di belahan bumi selatan: Mx = τy/(ρ f), My = −τx/(ρ f) (air bergerak 90° ke kiri arah angin). "
  "(4) Diproyeksikan ke arah ke laut (NNE): M_off = Mx·e_off,x + My·e_off,y. Positif = menjauhi pantai = upwelling. "
  "(5) Komponen tegangan sejajar pantai τ_along = τ·e_along (positif ke ESE). [s2_main.py: bagian D7]")

# ================= 3. Tab 1 =================
H("3. Tab 1 · Ringkasan")
IMG("g1_ringkasan.png", 12, "Tab 1 di dashboard.")
TABLE([
    ["Teks ringkasan", f"Kalimat kesimpulan. Angka di dalamnya: kecepatan angin DJF {n(djf['wind_speed_ms'])} m/s, kontras SST Feb {n(abs(dT['Feb']), 2)} °C, rasio klorofil {n(chl['Feb']/chl['Agu'])}×.",
     "D7, D4, D5", "Dibaca dari ekman_musim, sst_beda_pantai_minus_lepas, chl_pantai_klim_mgm3 (lihat baris kartu di bawah). Kalimat tafsirnya ditulis oleh kelompok."],
    ["Kartu 'Des–Mar'", "Musim upwelling, puncak Februari.", "D7, D4, D5",
     f"Label ini tafsiran, tidak dihitung otomatis. Dasarnya: M_off positif pada {UP0}–{UP1} ({len(upm)} bulan) tetapi > 5 m²/s hanya Des–Mar; puncak M_off, kontras SST, dan klorofil sama-sama di Februari."],
    ["Kartu transpor Ekman DJF", f"{sg(djf['M_off_m2s'], 2)} m²/s menjauhi pantai. Setara {n(djf['M_off_per100km_Sv'], 2)} Sv per 100 km pantai.", "D7 ERA5 u10, v10",
     "Rantai perhitungan inti (bagian 2), lalu rata-rata 30 bulan Des, Jan, Feb 2015–2024. Sv per 100 km = M_off × 10⁵ m / 10⁶."],
    ["Kartu klorofil", f"{n(chl['Feb']/chl['Agu'])}× = Feb {n(chl['Feb'], 3)} ÷ Agu {n(chl['Agu'], 3)} mg/m³.", "D5",
     "Per bulan: rata-rata log10 CHL di pita 3–50 km; klimatologi per bulan kalender; 10^x. Rasio Feb/Agu."],
    ["Kartu SST pantai − lepas", f"{n(min(dT.values()), 2)} °C (paling negatif = Feb).", "D4 OSTIA",
     "Klimatologi SST pita 3–50 km dikurangi klimatologi SST 150–300 km, untuk tiap bulan; ditampilkan nilai minimum dari 12 bulan."],
    ["Grafik batang + garis", f"Batang = M_off klimatologi bulanan (biru positif, merah negatif), sumbu kiri. Garis hijau = klorofil pantai klimatologi, sumbu kanan. Mis. Feb {n(ek['Feb']['M_off_m2s'], 2)} m²/s; Agu {n(ek['Agu']['M_off_m2s'], 2)} m²/s.",
     "D7, D5", "ekman_bulanan_klim (rata-rata per bulan kalender dari deret bulanan M_off) dan chl_pantai_klim_mgm3."],
])

# ================= 4. Tab 2 =================
H("4. Tab 2 · Peta")
IMG("g2_peta_feb.png", 12, "Tab 2: lapisan anomali SST musiman, Februari, dengan panah angin.")
P("Peta dasar: Esri World Ocean Base (hanya latar). Garis hitam = garis pantai 0 m, garis biru putus-putus = isobat 200 m; keduanya kontur dari GEBCO (D8) yang "
  "disederhanakan (setiap titik ke-3, dibuang segmen pendek) dan disimpan sebagai coast.geojson. Kotak jingga putus-putus = kotak kartu kasus "
  "138–141° BT, 1,5–3° LS. Titik putih = empat titik analisis (lihat tab 3). [s4_dashboard_data.py]")
P("Setiap lapisan peta adalah gambar PNG per bulan yang diwarnai dari grid aslinya. Angka di bawah legenda (posisi kursor) diambil dari grid yang dijarangkan "
  "(sekitar 30×30 titik) dengan memilih titik grid terdekat, jadi bisa berbeda sedikit dari piksel gambar.")
L = DB["layers"]
TABLE([
    ["SST klimatologi", "SST rata-rata tiap bulan kalender, °C (skala 28,3–30,6).", "D4 OSTIA", "SST harian → bulanan → rata-rata semua tahun per bulan kalender. 12 bingkai."],
    ["Anomali SST musiman", "Klimatologi bulan − rata-rata tahunan, °C (−1 s.d. +1). Biru di pantai Des–Mar = zona dingin.", "D4", "Lihat 'anomali musiman' di bagian 2."],
    ["SST bulanan", "SST setiap bulan Jan 2015 – Des 2024 (120 bingkai), °C.", "D4", "Rata-rata bulanan dari data harian, tanpa olahan lain."],
    ["Klorofil-a klimatologi", "mg/m³, skala log 0,05–3.", "D5", "10^(rata-rata log10 CHL per bulan kalender) per piksel."],
    ["Klorofil-a bulanan", "mg/m³ setiap bulan (120 bingkai). Piksel kosong = darat/tanpa data.", "D5", "Nilai asli produk L4, tanpa olahan."],
    ["SLA klimatologi", "cm, −8 s.d. +8. Rendah (ungu) di pantai pada Feb.", "D3 DUACS", "SLA harian → bulanan (Jan 2015–Okt 2024) → klimatologi per bulan → dikurangi rata-rata 12 bulan → ×100."],
    ["Kecepatan arus 0–50 m", "|u| m/s, 0–0,8.", "D6 GLORYS uo, vo", "uo dan vo dirata-rata lapisan 0–50 m, klimatologi per bulan, lalu √(u²+v²)."],
    ["MLD", "Kedalaman lapisan campuran, m (8–30).", "D6 mlotst", "Klimatologi per bulan dari mlotst bulanan."],
    ["Panah angin (hitam)", "Arah dan kuat angin 10 m. Panjang panah = 0,045° per m/s.", "D7 u10, v10", "Klimatologi bulanan u10, v10 di setiap titik grid 0,25°. Pada lapisan bulanan (120 bingkai) panah tetap klimatologi bulan kalender itu, bukan angin bulan tersebut."],
    ["Panah arus (putih)", "Arah arus 0–50 m. Panjang = 0,35° per m/s.", "D6", "Klimatologi bulanan uo, vo 0–50 m, setiap titik grid ke-3. Sama seperti angin: selalu klimatologi."],
])
IMG("g2_peta_agu.png", 9, "Contoh peta Agustus: anomali SST, angin dari tenggara.")
H("Grafik profil SST lintas pantai dan radius deformasi", 2)
TABLE([
    ["Empat garis musim", "Anomali SST musiman (°C) sebagai fungsi jarak dari pantai, per bin 10 km sampai 300 km.", "D4",
     "Untuk tiap musim: rata-rata klimatologi bulan-bulan musim itu − rata-rata tahunan, lalu dirata-rata per bin jarak 0–10, 10–20, … km (bujur 138,3–140,8°). [s2_main.py: D4_profil_lintas_pantai.csv]"],
    ["Garis merah putus-putus 'R'", f"R = {n(rd['R_2p5S_km'], 0)} km, radius deformasi baroklinik.", "D6 GLORYS thetao, so",
     f"R = c/|f|. c = √(g′H₁H₂/(H₁+H₂)) dengan H₁ = D20 rata-rata = {n(gi['H1_D20_m'], 1)} m, H₂ = 4000 m (asumsi kedalaman laut), "
     f"g′ = g(ρ₂−ρ₁)/ρ₀ = {n(gi['gprime'], 4)} m/s², ρ₁ dan ρ₂ = densitas rata-rata di atas dan di bawah D20 dari profil 60–200 km. Hasil c = {n(gi['c_2lapis_ms'], 2)} m/s."],
    ["Garis biru titik-titik 'lebar zona dingin'", f"{n(lz['lebar_efolding_km'], 0)} km.", "D4",
     f"Bulan dengan kontras pantai–lepas terbesar ({lz['bulan']}). Profil SST klimatologi bulan itu per bin 10 km dikurangi rata-rata bin ≥ 230 km. "
     f"Nilai bin pertama = {n(lz['SST_pantai_minus_ref_C'], 2)} °C. Lebar = jarak bin pertama tempat selisih sudah lebih kecil dari 1/e (≈37%) nilai pantai."],
    ["Teks di samping grafik", f"Rasio lebar/R = {n(100*lz['lebar_efolding_km']/rd['R_2p5S_km'], 0)}%. Jarak 2,5° LS ke ekuator = {n(rd['jarak_2p5S_ke_ekuator_km'], 0)} km (= 2,5 × 111).", "turunan", "Perbandingan sederhana dua angka di atas."],
])
P(f"Catatan: kontras −0,59 °C di kartu tab 1 dan −0,84 °C di sini berbeda karena pembandingnya beda: tab 1 memakai pita 3–50 km vs 150–300 km, "
  f"sedangkan profil ini memakai bin 0–10 km vs ≥ 230 km.", i=True, size=9.5)

# ================= 5. Tab 3 =================
H("5. Tab 3 · Stasiun & deret waktu")
IMG("g3_deret.png", 12, "Tab 3: peta titik analisis dan deret waktu.")
pts = "; ".join(f"{p['id']} {p['name']} ({n(abs(p['lat']), 2)}° LS, {n(p['lon'], 2)}° BT)" for p in DB["points"])
TABLE([
    ["Peta titik", f"Empat titik: {pts}. Belah ketupat = stasiun pasut Lombrum (di luar kotak kasus).", "pilihan kelompok", "Titik dipilih manual di laut dekat pantai (P1–P3) dan lepas pantai (L1) untuk contoh."],
    ["Grafik 3 panel per titik", "SST (°C), klorofil (mg/m³, sumbu log), SLA (cm) bulanan 2015–2024.", "D4, D5, D3",
     "Rata-rata kotak ±0,12° di sekitar titik untuk tiap bulan. Klorofil dirata-rata dalam log10. SLA ×100 (cm), tidak dikurangi klimatologi."],
    ["Deret pita pantai (4 panel)", "SST pantai dan lepas; klorofil pantai; batang M_off; Niño3.4. 120 bulan.", "D4, D5, D7, D10",
     "Deret bulanan dari s2_main.py (deret_bulanan_gabungan.csv). SST 3–50 km dan 150–300 km; Chl 3–50 km; M_off rantai inti; Niño3.4 apa adanya. Judul bagian 'pita pantai (3–60 km)' adalah ringkasan; rentang tepat per variabel ada di bagian 2."],
    ["Siklus musiman gabungan (5 panel)", f"M_off, SST pantai & lepas, Chl, arus sejajar pantai (cm/s, + ke ESE), SLA pantai (cm).", "D7, D4, D5, D6, D3",
     f"Dihitung di browser: rata-rata aritmetika semua nilai bulan kalender yang sama dari deret bulanan di atas. Untuk klorofil ini rata-rata aritmetika "
     f"dari rata-rata geometrik bulanan, jadi Feb = {n(chl_feb_js, 3)} mg/m³, sedikit berbeda dari {n(chl['Feb'], 3)} di tab 1 (rata-rata geometrik penuh)."],
])
H("Lag-korelasi terhadap Niño3.4", 2)
IMG("g3_lag.png", 11, "Grafik lag-korelasi.")
rows = []
for k in LC["r"]:
    L_, rb, r0 = best_lag(k)
    rows.append([k, f"r lag 0 = {n(r0, 2)}; |r| terbesar pada lag {L_} (r = {n(rb, 2)})"])
t = doc.add_table(rows=1, cols=2); t.style = "Table Grid"
t.rows[0].cells[0].text = "Variabel (anomali bulanan)"; t.rows[0].cells[1].text = "Hasil"
for a, b in rows:
    c = t.add_row().cells; c[0].text = a; c[1].text = b
for row in t.rows:
    for c in row.cells:
        for p in c.paragraphs:
            for r in p.runs: r.font.size = Pt(8.5)
doc.add_paragraph()
P("Cara hitung: setiap deret diubah jadi anomali bulanan, Niño3.4 digeser L bulan (L = −6 … +12; L positif = Niño3.4 mendahului), lalu koefisien korelasi "
  "Pearson r dihitung pada bulan yang datanya lengkap. [s4_dashboard_data.py: lagcorr]. Lag negatif berarti variabel lokal mendahului Niño3.4; "
  "puncak M_off di lag −6 sebaiknya tidak ditafsirkan sebagai sebab-akibat (r kecil dan deret hanya 10 tahun).", size=9.5)

H("Stasiun pasut Lombrum", 2)
IMG("g3_pasut.png", 12, "Bagian stasiun pasut.")
cons = ", ".join(f"{c['name']} {n(c['amp_cm'], 1)} cm" for c in ST["constituents"][:4])
TABLE([
    ["Teks stasiun", f"Kelengkapan {n(ST['completeness'])}%, Formzahl F = {n(ST['formzahl'], 2)}, r dengan SLA pantai Papua = {n(ST['r_vs_sla_papua'], 2)}.", "D1, D3",
     "Kelengkapan = persen jam 2015–2024 yang berisi data setelah kode kosong (< −9000) dan lonjakan dibuang. F = (K1+O1)/(M2+S2) dari amplitudo harmonik; 1,5 < F < 3 = campuran condong harian tunggal. r = korelasi residu bulanan Lombrum dengan SLA bulanan pita pantai Papua (5–60 km)."],
    ["Grafik mentah, prediksi, residu", "Jan–Feb 2019 jam-an, dalam m (rata-rata dibuang).", "D1",
     "Prediksi = rekonstruksi UTide (metode OLS, 12 konstituen: M2 S2 N2 K2 K1 O1 P1 Q1 MF MM SA SSA). Residu = observasi − prediksi. Garis hitam = residu yang difilter Butterworth orde 4 lolos-rendah 40 jam (filtfilt, per segmen data kontinu > 60 jam)."],
    ["Spektrum Welch", "Energi per frekuensi (siklus/hari), sumbu log. Puncak di ~1 dan ~2 siklus/hari = pasut harian dan setengah harian.", "D1",
     "Muka laut jam-an tahun 2018 (celah diinterpolasi), fs = 24 per hari, segmen 60 hari (scipy.signal.welch)."],
    ["Residu harian", "cm, 2015–2024.", "D1", "Rata-rata harian dari residu jam-an × 100."],
    ["Tabel konstituen", f"Amplitudo (cm) dan fase g (°), diurutkan dari terbesar. Empat terbesar: {cons}.", "D1", "Keluaran langsung utide.solve."],
])

# ================= 6. Tab 4 =================
H("6. Tab 4 · Prediksi vs hasil")
IMG("g4_prediksi.png", 12, "Tabel prediksi B1 dan hasil data.")
a = PRED["asumsi"]
P(f"Kolom 'Prediksi B1' dibaca dari prediksi_b1.json. Nilainya dihitung dari teori sebelum data diolah dengan asumsi: U₁₀ = {n(a['U10_ms'])} m/s, "
  f"τ = {n(a['tau_Nm2'], 3)} N/m², c = {n(a['c_ms'])} m/s, A_z = {n(a['Az_m2s'], 2)} m²/s, lintang {n(a['lat_deg'])}°. Kolom 'Selisih' = dari data − prediksi (hanya untuk baris angka).")
TABLE([
    ["f di 2,5° LS", f"Prediksi {PRED['baris'][0]['prediksi']:.2e}; data {f0:.2e} s⁻¹.", "rumus", "2Ω sin(−2,5°). Tidak bergantung data, jadi selisihnya 0."],
    ["M_off DJF", f"Prediksi 3,8; data {n(djf['M_off_m2s'], 2)} m²/s.", "D7",
     f"Prediksi: τ/(ρ|f|) = 0,025/(1025 × 6,36×10⁻⁶). Data: rantai inti, rata-rata DJF. Data lebih besar karena τ dihitung dari |U|U tiap 6 jam (rata-rata dari kuadrat > kuadrat dari rata-rata); angin DJF rata-rata {n(djf['wind_speed_ms'])} m/s dari {n(djf['wind_from_deg'], 0)}°."],
    ["M_off JJA", f"Prediksi −3,8; data {n(jja['M_off_m2s'], 2)} m²/s.", "D7", f"Sama, rata-rata Jun–Agu. Angin JJA {n(jja['wind_speed_ms'])} m/s dari {n(jja['wind_from_deg'], 0)}°."],
    ["Bulan menjauhi pantai", f"{UP0}–{UP1} ({len(upm)} bulan), puncak Feb.", "D7", "Bulan dengan M_off klimatologi > 0; puncak = bulan dengan M_off terbesar."],
    ["R di 2,5° LS", f"Prediksi 390; data {n(rd['R_2p5S_km'], 0)} km.", "D6",
     f"Prediksi 2,5/6,36×10⁻⁶. Data: c dua-lapis {n(gi['c_2lapis_ms'], 2)} m/s (lihat tab 2). Alternatif mode-1 Sturm–Liouville: c₁ = {n(gi['c1_SL_541m_ms'], 2)} m/s → R = {n(rd['R_c1SL_km'], 0)} km."],
    ["Lebar zona dingin", f"Prediksi ≈ R; data {n(lz['lebar_efolding_km'], 0)} km.", "D4", "e-folding profil SST (tab 2). Inilah prediksi yang gagal."],
    ["Kedalaman Ekman", f"{n(ke['D_E_2p5S'], 0)} m (teori sama dengan prediksi).", "rumus + D6",
     f"D_E = π√(2A_z/|f|). Pembanding: MLD GLORYS pita 5–60 km hanya {n(min(R['mld_klim_m'].values()), 1)}–{n(max(R['mld_klim_m'].values()), 1)} m."],
    ["Arah arus pantai DJF", f"{sg(ap['DJF (monsun barat laut)']*100, 0)} cm/s (ke ESE); JJA {n(ap['JJA (monsun tenggara)']*100, 0)} cm/s (ke WNW).", "D6",
     "uo, vo rata-rata 0–50 m, diproyeksikan ke arah sejajar pantai (110,3°), rata-rata pita 5–60 km, lalu rata-rata bulan musim."],
    ["Tanda regresi SST thd Niño3.4", f"{sg(rg['SST_pantai']['lag0']['slope'], 2)} °C/°C, r = {n(rg['SST_pantai']['lag0']['r'], 2)}.", "D4, D10",
     "Regresi linier kuadrat terkecil anomali bulanan SST pantai (3–50 km) terhadap Niño3.4, lag 0, n = 120."],
])
H("Teks 'Di mana teori sederhana gagal'", 2)
P(f"Angka di dalamnya: R_eq = √(c/β) = {n(rd['R_eq_km'], 0)} km (radius deformasi ekuatorial); D_E di 1° LS = {n(ke['D_E_1S'], 0)} m dan di 0,5° LS = {n(ke['D_E_0p5S'], 0)} m "
  f"(rumus D_E sama dengan f lintang itu); D20 = {n(gi['H1_D20_m'], 0)} m; MLD 12–17 m (mld_klim_m); lebar paparan ke isobat 200 m 3–25 km "
  f"(dari GEBCO: untuk tiap bujur 138,5–140,75° langkah 0,25°, jarak dari daratan paling utara ke titik pertama yang lebih dalam dari 200 m, × 111 km). "
  f"Ekman pumping w_E = ∂/∂x(τy/ρf) − ∂/∂y(τx/ρf) dengan f berubah menurut lintang (titik |φ| < 0,3° dibuang), dirata-rata 100–300 km lepas pantai: "
  f"Des {sg(R['wE_lepas_pantai_m_per_hari']['Des'])}, Feb {sg(R['wE_lepas_pantai_m_per_hari']['Feb'])}, Agu {sg(R['wE_lepas_pantai_m_per_hari']['Agu'])} m/hari. "
  f"Waktu spin-up 2π/|f| = {n(ke['spinup_inertial_days_2p5S'])} hari di 2,5° LS. [s2_main.py, s1_small.py: shelf_width_km_to_200m]")
H("Grafik budget panas lapisan campuran", 2)
TABLE([
    ["Batang jingga 'Q_net'", f"Pemanasan oleh fluks permukaan, °C/bulan. Mis. Jan {sg(B['Jan']['Qnet'], 2)}.", "D7 ssr, str, slhf, sshf; D6 mlotst",
     f"Q_net = ssr + str + slhf + sshf (W/m², positif = laut menerima panas; Jan {n(R['Qnet_klim_Wm2']['Jan'], 0)} W/m²), rata-rata pita 10–90 km, klimatologi per bulan. "
     "Laju = Q_net / (ρ c_p MLD) × 86400 × 30 (°C per 30 hari), MLD klimatologi bulan yang sama."],
    ["Garis hitam 'dSST/dt'", f"Perubahan SST pantai terukur, °C/bulan. Jan {sg(B['Jan']['dSST_dt'], 2)}.", "D4",
     "Selisih terpusat klimatologi SST pita 3–50 km: (SST bulan berikut − SST bulan sebelumnya)/2, siklik Des↔Jan."],
    ["Batang biru 'residu'", f"Bagian yang harus dikerjakan proses laut. Jan {sg(B['Jan']['residu_laut'], 2)} °C/bulan.", "turunan",
     "residu = dSST/dt − pemanasan Q_net. Negatif = laut mendinginkan (upwelling, pencampuran, adveksi)."],
])
P("Keterbatasan: radiasi matahari yang menembus di bawah MLD tipis tidak dikoreksi, sehingga Q_net dan residu sama-sama terlalu besar. Yang bermakna adalah tanda dan polanya.", i=True, size=9.5)

# ================= 7. Tab 5 =================
H("7. Tab 5 · Uji klaim")
IMG("g5_klaim.png", 12, "Tab 5: vonis, tiga kartu bukti, dan grafik M terhadap lintang.")
TABLE([
    ["Label SALAH", "Vonis kelompok atas klaim 'dekat ekuator tidak mungkin upwelling Ekman'.", "tafsiran", "Berdasarkan tiga kartu bukti dan tab 4. Rentang lintang pantai 1,5–2,6° LS dari garis pantai GEBCO."],
    ["Kartu 'Teori'", f"f(2,5° LS) = {f0:.2e} s⁻¹, sekitar 1/5 nilai di 12° LS.", "rumus", "sin 2,5° / sin 12° ≈ 0,21. Karena M = τ/(ρ|f|), angin yang sama memberi M ≈ 5× lebih besar."],
    ["Kartu 'Angin & SST'", f"M_off DJF {sg(djf['M_off_m2s'], 2)} m²/s ({n(djf['M_off_per100km_Sv'], 2)} Sv/100 km); SST pantai Feb {n(abs(dT['Feb']), 2)} °C lebih dingin.", "D7, D4", "Sama dengan kartu tab 1."],
    ["Kartu 'Klorofil & muka laut'", f"Chl Feb {n(chl['Feb'], 2)} vs Agu {n(chl['Agu'], 2)} mg/m³; SLA pantai Feb {n(sla['Feb'])} cm (terendah).", "D5, D3",
     "Chl seperti tab 1. SLA: rata-rata pita 5–60 km per bulan, klimatologi, dikurangi rata-rata 12 bulan, × 100."],
    ["Grafik M vs lintang", f"Garis M = τ/(ρ|f(φ)|) untuk φ = 0,25–10°, dengan τ DJF terukur = {n(djf['tau_along'], 4)} N/m². Pita biru = 1,5–2,6° (pantai kasus); pita merah = 0–0,5° (teori runtuh).",
     "D7 + rumus", "τ_along DJF dari ERA5 (rata-rata Des–Feb). Sumbu y log. Di |φ| < 0,5° M menuju tak hingga dan spin-up > sebulan, jadi rumus tidak berlaku."],
])

# ================= 8. Tab 6 =================
H("8. Tab 6 · Kalkulator")
IMG("g6_kalk.png", 12, "Tab 6: masukan (kiri), hasil dan grafik (kanan).")
P(f"Nilai awal penggeser: U = {n(djf['wind_speed_ms'], 2)} m/s dan arah {n(djf['wind_from_deg'], 0)}° (angin DJF ERA5), lintang 2,5° LS, "
  f"azimut pantai {n(R['sumbu_pantai']['along_bearing_deg'])}° (GEBCO), H₁ = {n(gi['H1_D20_m'], 1)} m dan g′ = {n(gi['gprime'], 4)} m/s² (GLORYS), lebar pita 30 km. "
  "Semua hitungan berjalan di browser (app.js, fungsi calc) dengan rumus berikut:")
TABLE([
    ["Komponen angin", "u, v (m/s)", "masukan", "u = −U sin(arah), v = −U cos(arah) (arah = dari mana angin datang)."],
    ["Tegangan angin", "τx, τy (N/m²)", "masukan", "τ = 1,22 × 1,3×10⁻³ × U × (u, v)."],
    ["Transpor Ekman ke laut", "kartu pertama (m²/s) + teks upwelling/downwelling", "masukan",
     "Mx = τy/(1025 f), My = −τx/(1025 f); arah ke laut = arah sejajar pantai diputar 90° berlawanan jarum jam; M_off = proyeksi M ke arah itu."],
    ["Kecepatan vertikal", "kartu kedua (m/hari)", "masukan", "w = M_off / lebar pita × 86400."],
    ["Radius deformasi", "kartu ketiga (km), plus R_eq", "masukan",
     "c = √(g′ H₁ × 4000/(H₁ + 4000)); R = c/|f|; R_eq = √(c/β), β = 2Ω cos φ / 6,371×10⁶."],
    ["Kedalaman Ekman", "kartu keempat (m) dan τ sejajar pantai", "masukan", "D_E = π√(2 × 0,01/|f|); τ_along = τ · arah sejajar pantai."],
    ["Peringatan merah", "muncul jika R > jarak ke ekuator", "masukan", "Jarak ke ekuator = lintang × 111 km."],
    ["Grafik |M| vs lintang", "garis untuk angin yang sama di lintang 0,25–12°; titik merah = pilihan", "masukan", "|M(φ)| = |M_off| × |f(pilihan)| / |f(φ)|."],
])

# ================= 9. Tab 7 =================
H("9. Tab 7 · Skenario H8 (contoh)")
IMG("g7_sken.png", 12, "Tab 7: skenario contoh El Niño.")
P("Skenario resmi H8 belum diberikan dosen; yang tampil adalah contoh El Niño kuat dengan Niño3.4 = +2,5 °C.", i=True)
TABLE([
    ["Perubahan SST pantai", f"{sg(pr['sst'], 2)} °C", "D4, D10", f"2,5 × kemiringan regresi lag 0 ({sg(rg['SST_pantai']['lag0']['slope'], 4)} °C/°C)."],
    ["Perubahan SLA pantai", f"{sg(pr['sla'], 1)} cm", "D3, D10", f"2,5 × kemiringan pada lag dengan |r| terbesar ({rg['SLA_pantai']['terbaik']}: {sg(rg['SLA_pantai']['nilai_terbaik']['slope'], 2)} cm/°C, r = {n(rg['SLA_pantai']['nilai_terbaik']['r'], 2)}). Lag diuji 0, 1, 2, 3, 4, 6 bulan."],
    ["Perubahan D20", f"{sg(pr['d20'], 0)} m", "D6, D10", f"2,5 × kemiringan {rg['D20']['terbaik']} ({sg(rg['D20']['nilai_terbaik']['slope'], 2)} m/°C, r = {n(rg['D20']['nilai_terbaik']['r'], 2)}). D20 = kedalaman isoterm 20 °C dari profil thetao rata-rata pita 5–60 km (interpolasi linier)."],
    ["Perubahan klorofil", f"{sg(pr['chl'], 0)}%", "D5, D10", f"(10^(2,5 × {n(rg['log10Chl_pantai']['lag0']['slope'], 4)}) − 1) × 100; r = {n(rg['log10Chl_pantai']['lag0']['r'], 2)} (lemah)."],
    ["Cek Feb 2016 vs Feb 2021", f"Niño3.4 {n(S['nino'][i16], 2)} vs {n(S['nino'][i21], 2)}; SST pantai {n(S['sst'][i16], 2)} vs {n(S['sst'][i21], 2)} °C; Chl {n(S['chl'][i16], 2)} vs {n(S['chl'][i21], 2)} mg/m³.",
     "D4, D5, D10", f"Nilai bulan itu dari deret pita pantai. Klimatologi Feb (dihitung di browser): SST {n(clim_js(S['sst'], 2), 2)} °C, Chl {n(chl_feb_js, 2)} mg/m³."],
    ["Grafik anomali SST vs Niño3.4", "Garis biru = anomali bulanan SST pantai (°C, sumbu kiri); garis titik abu = Niño3.4 (sumbu kanan).", "D4, D10", "Anomali = SST bulan itu − klimatologi bulan kalender (dihitung di browser)."],
])

# ================= 10. Tab 8 =================
H("10. Tab 8 · Metode & data")
IMG("g8_metode.png", 11, "Tab 8.")
P("Tab ini tidak berisi angka hasil baru. Tabel dataset sama dengan bagian 1 dokumen ini; daftar langkah pengolahan merangkum bagian 2–9; "
  "tabel terakhir berisi nama, NIM, dan pembagian kerja anggota kelompok.")

# ================= 11. Konstistensi =================
H("11. Hal yang perlu diketahui saat membaca angka")
BL(" pita pantai tiap dataset berbeda (3–50, 5–60, 10–90 km) karena resolusi grid berbeda (0,05° sampai 0,25°); angka 'pantai' antar-dataset tidak diambil dari piksel yang persis sama.", "Pita berbeda:")
BL(" label 'Des–Mar' adalah tafsiran untuk bulan dengan transpor kuat; secara hitungan transpor ke laut positif pada Nov–Apr.", "Musim upwelling:")
BL(f" klimatologi klorofil di tab 1 ({n(chl['Feb'], 3)} Feb) adalah rata-rata geometrik penuh, sedangkan grafik musiman di tab 3 ({n(chl_feb_js, 3)}) rata-rata aritmetika dari nilai bulanan.", "Dua klimatologi klorofil:")
BL(" panah angin dan arus pada lapisan bulanan (Jan 2015 … Des 2024) adalah klimatologi bulan kalender, bukan kondisi bulan itu.", "Panah peta:")
BL(" regresi (tab 4 dan 7) menguji lag 0–6 bulan; grafik lag-korelasi tab 3 menguji −6 sampai +12. Karena itu 'lag terbaik' bisa berbeda.", "Rentang lag:")
BL(" Lombrum (PNG), bukan Jayapura; hanya pembanding regional.", "Stasiun pasut:")
BL(" ERA5 0,25° tercampur darat di dekat pantai; klorofil L4 mengisi celah awan; altimetri kurang akurat < 20 km dari pantai; GLORYS bulanan dan hanya sampai 541 m (c₁ Sturm–Liouville adalah batas bawah).", "Resolusi dan produk:")

H("Skrip", 2)
P("s1_small.py (pasut, klorofil, Niño3.4, GEBCO) → s2_main.py (ERA5, OSTIA, GLORYS, SLA, regresi, budget panas; menulis hasil_lengkap.json) → "
  "s4_dashboard_data.py (gambar peta, deret, stasiun; menulis docs/data/dashboard.json) → docs/app.js (menampilkan, plus hitungan kalkulator dan klimatologi tab 3/7). "
  "Dokumen ini dibuat oleh s6_penjelasan.py dari dashboard.json.")

doc.save(OUTF)
print("ok", OUTF)

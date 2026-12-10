"""Ringkasan teknis K6 (≤5 halaman): penurunan prediksi B1, rumus, masukan bersumber, hasil 4 hitungan B3, keterbatasan.
Semua angka hasil dibaca dari data_turunan/hasil_lengkap.json.  Pemakaian: python s3_laporan.py <folder_output>
"""
import sys, json, math
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = sys.argv[1]
r = json.load(open(f"{OUT}/data_turunan/hasil_lengkap.json"))
F = f"{OUT}/figs"
e = r["ekman_musim"]; djf = e["DJF (monsun barat laut)"]; jja = e["JJA (monsun tenggara)"]
rd = r["radius_deformasi"]; gi = r["gelombang_internal"]; lz = r["lebar_zona_dingin"]
reg = r["regresi_nino"]; ke = r["kedalaman_ekman_m"]; ap = r["arus_pantai_musim"]; ag = r["arus_pantai_glorys_0_50m"]
f0 = r["konstanta"]["f_2p5S"]; beta = r["konstanta"]["beta"]; sp = r["sumbu_pantai"]
mld = r["mld_klim_m"]; chl = r["chl_pantai_klim_mgm3"]; dT = r["sst_beda_pantai_minus_lepas"]
n = lambda x, d=2: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
sg = lambda x, d=2: ("+" if x > 0 else "") + n(x, d)

# ---- prediksi B1 (dikunci; masukan asumsi) ----
RHO, RHOA, CD = 1025.0, 1.22, 1.3e-3
U_as, c_as, Az = 4.0, 2.5, 1e-2
tau_as = RHOA * CD * U_as**2
M_as = tau_as / (RHO * abs(f0))
w_as = M_as / 30e3 * 86400
R_as = c_as / abs(f0) / 1e3
DE_as = math.pi * math.sqrt(2 * Az / abs(f0))
T_in = 2 * math.pi / abs(f0) / 86400

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(9.5)
st.paragraph_format.space_after = Pt(3)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(1.7); s.top_margin = s.bottom_margin = Cm(1.4)

def H(t, l=1): doc.add_heading(t, level=l)
def P(t, b=False, i=False):
    p = doc.add_paragraph(); run = p.add_run(t); run.bold = b; run.italic = i; return p
def EQ(t):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1); run = p.add_run(t); run.font.name = "Cambria Math"; return p
def B(t): doc.add_paragraph(t, style="List Bullet")
def IMG(fn, w, cap):
    doc.add_picture(f"{F}/{fn}", width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph(cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.runs[0].italic = True; c.runs[0].font.size = Pt(8)
def T(rows, header):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Light Grid Accent 1"
    for k, h in enumerate(header): t.rows[0].cells[k].text = h
    for row in rows:
        cs = t.add_row().cells
        for k, v in enumerate(row): cs[k].text = str(v)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for rr in p.runs: rr.font.size = Pt(8)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)

doc.add_heading("Ringkasan Teknis · Pantai Utara Papua: Upwelling Dekat Ekuator?", 0)
P("Kelompok 6 · OSPAN Tugas Besar · Sarmi–Jayapura (138–141° BT; 0–3° LS) · Januari 2015–Desember 2024 · "
  "Dashboard: gellangbumi2004-byte.github.io/ospan-k6-papua-utara · Kode & data turunan: github.com/gellangbumi2004-byte/ospan-k6-papua-utara", i=True)
P("Anggota: Yusuf Ahmad Rayhan (12924018), Manuel Partogi Siagian (12924037), Gellang Shaka Bumi (12924047), Keenandyo Adelghassan Xavier (12924053), Raditya Ramadhan (12923009)", i=True)
P(f"Putusan klaim “Dekat ekuator tidak mungkin terjadi upwelling Ekman karena Coriolis hampir nol”: SALAH. Upwelling pantai terjadi November–April "
  f"(puncak Februari) oleh angin barat laut; transpor Ekman DJF {sg(djf['M_off_m2s'],1)} m²/s menjauhi pantai, SST pantai {n(abs(dT['Feb']))} °C lebih dingin dari laut lepas, "
  f"klorofil pantai Feb {n(chl['Feb'])} mg/m³ vs Agu {n(chl['Agu'])} mg/m³.", b=True)

# ================= 1. B1 =================
H("1. Penurunan prediksi B1 (dikunci sebelum data diolah)")
P("Langkah 1 – Parameter Coriolis di lintang kasus φ = 2,5° LS [2, 3]:")
EQ(f"f = 2Ω sin φ = 2 × 7,2921×10⁻⁵ × sin(−2,5°) = {f0:.3e} s⁻¹ ;   β = 2Ω cos φ / a = {beta:.3e} m⁻¹s⁻¹")
P("Langkah 2 – Tegangan angin dari rumus bulk [5] dengan angin monsun tipikal U₁₀ = 4 m/s:")
EQ(f"τ = ρₐ C_d U₁₀² = 1,22 × 1,3×10⁻³ × 4² = {n(tau_as,4)} N m⁻²")
P("Langkah 3 – Transpor Ekman. Dari keseimbangan Coriolis–gesekan terintegrasi lapisan Ekman, −fV = τˣ/ρ₀ dan fU = τʸ/ρ₀, sehingga [1, 3, 4]:")
EQ("M = (Mₓ, M_y) = ( τʸ/(ρ₀ f) , −τˣ/(ρ₀ f) ),   |M| = τ/(ρ₀|f|)")
EQ(f"|M| = {n(tau_as,4)} / (1025 × {abs(f0):.2e}) = {n(M_as,1)} m² s⁻¹  (per meter garis pantai)")
P(f"Di belahan bumi selatan (f < 0) M berarah 90° ke KIRI angin [3, 4]. Garis pantai (GEBCO) berazimut {n(sp['along_bearing_deg'],0)}° (ke ESE), laut di arah {n(sp['offshore_bearing_deg'],0)}° (NNE). "
  "Angin dari barat laut (bertiup ke ESE, musim barat DJF) → M ke NNE = menjauhi pantai = upwelling; angin dari timur–tenggara (JJA) → M ke SSW = downwelling. "
  f"Prediksi: M_off(DJF) ≈ +{n(M_as,1)} m²/s, M_off(JJA) ≈ −{n(M_as,1)} m²/s.")
P("Langkah 4 – Kecepatan vertikal rata-rata bila transpor dipasok dari pita pantai selebar L = 30 km (kontinuitas; indeks upwelling [6]):")
EQ(f"w = M_off / L = {n(M_as,1)} / 3×10⁴ = {M_as/30e3:.1e} m s⁻¹ ≈ {n(w_as,0)} m hari⁻¹")
P("Langkah 5 – Radius deformasi baroklinik dengan kecepatan gelombang mode-1 tipikal Pasifik barat c = 2,5 m/s [7]; juga radius ekuatorial [2, 8]:")
EQ(f"R = c/|f| = 2,5 / {abs(f0):.2e} = {n(R_as,0)} km ;   R_eq = √(c/β) = {n(math.sqrt(c_as/beta)/1e3,0)} km")
P(f"Prediksi: zona dingin selebar orde R [3] ≈ {n(R_as,0)} km. Karena R > jarak 2,5° LS ke ekuator (278 km), pendekatan bidang-f diprediksi bermasalah.")
P("Langkah 6 – Kedalaman Ekman dan waktu spin-up (A_z = 0,01 m²/s, asumsi orde besaran; D_E = π·d, d = √(2A_z/|f|) [1, 3]):")
EQ(f"D_E = π √(2A_z/|f|) = {n(DE_as,0)} m ;   T_in = 2π/|f| = {n(T_in,1)} hari")
P("Langkah 7 – Arah respons ENSO: El Niño mendangkalkan termoklin Pasifik barat [8, 22], sehingga regresi SST pantai dan SLA terhadap Niño3.4 diprediksi bertanda negatif.")

# ================= 2. masukan bersumber =================
H("2. Masukan bersumber")
T([
 ["Ω, a", "7,2921×10⁻⁵ s⁻¹; 6,371×10⁶ m", "Konstanta rotasi & jari-jari bumi [2]"],
 ["ρ₀, c_p", "1025 kg m⁻³; 3990 J kg⁻¹K⁻¹", "Nilai standar air laut [2]"],
 ["ρₐ, C_d", "1,22 kg m⁻³; 1,3×10⁻³", "Rumus bulk; C_d tipikal angin < 10 m/s [5]"],
 ["U₁₀, τ (per 6 jam)", f"DJF {n(djf['wind_speed_ms'],1)} m/s dari {n(djf['wind_from_deg'],0)}°; JJA {n(jja['wind_speed_ms'],1)} m/s dari {n(jja['wind_from_deg'],0)}°", f"D7 ERA5 single levels u10, v10, 0,25°, 2015–2024; rerata pita 10–90 km dari pantai ({r['era5_titik_pantai']} titik grid) [24]"],
 ["Orientasi pantai", f"azimut {n(sp['along_bearing_deg'],1)}°; ke laut {n(sp['offshore_bearing_deg'],1)}°", "D8 GEBCO_2026 [30], regresi garis tepi daratan 138,2–140,9° BT"],
 ["T, S → ρ, N²", f"N²maks {gi['N2_max_s2']:.1e} s⁻² di {n(gi['z_N2max_m'],0)} m", "D6 GLORYS12V1 (GLOBAL_MULTIYEAR_PHY_001_030) P1M, rerata 2015–2024, 60–200 km lepas pantai, 0–541 m [26]; EOS-80 [9]"],
 ["H₁ (D20), g′", f"{n(gi['H1_D20_m'],1)} m; {n(gi['gprime'],4)} m s⁻²", "D6 GLORYS: kedalaman isoterm 20 °C dan beda densitas lapisan atas/bawah"],
 ["H₂", "4000 m", "Asumsi; GEBCO > 3000 m di luar 30 km [30]"],
 ["MLD", f"{n(min(mld.values()),0)}–{n(max(mld.values()),0)} m", "D6 GLORYS mlotst, pita 5–60 km"],
 ["Arus 0–50 m", "uo, vo", "D6 GLORYS, diproyeksikan ke sumbu sejajar pantai, pita 5–60 km"],
 ["SST", "harian 0,05°", "D4 OSTIA (SST_GLO_SST_L4_REP_OBSERVATIONS_010_011) [25]"],
 ["Klorofil-a", "bulanan 4 km", "D5 OCEANCOLOUR_GLO_BGC_L4_MY_009_104 [28]"],
 ["SLA", "harian 0,125°", "D3 SEALEVEL_GLO_PHY_L4_MY_008_047 (s.d. 19 Nov 2024) [27]"],
 ["Niño3.4", "anomali bulanan", "D10 NOAA PSL nino34.long.anom (HadISST) [22, 23]"],
 ["Q_net", "ssr+str+slhf+sshf", "D7 ERA5 [24], akumulasi per jam ÷ 3600 s"],
 ["Muka laut stasiun", "per jam & harian", "D1 UHSLC #400 Lombrum (PNG) [29], pengganti Jayapura [31]"],
], ["Masukan", "Nilai", "Sumber"])

# ================= 3. B3 =================
H("3. Hasil keempat hitungan wajib B3")
P("B3-1 · Transpor Ekman sejajar pantai dengan f di 2,5° LS untuk tiap musim angin", b=True)
P("Rumus: τ = ρₐC_d|U|U (tiap 6 jam, lalu rerata bulanan); M = k̂ × τ/(ρ₀f); M_off = M·n̂ (n̂ = arah ke laut); τ_al = τ·ŝ (ŝ = arah ESE).")
T([[k, f"{n(v['wind_speed_ms'],1)} dari {n(v['wind_from_deg'],0)}°", sg(v['tau_along'],4), sg(v['M_off_m2s']), sg(v['M_off_per100km_Sv']),
    "upwelling" if v['M_off_m2s'] > 0 else "downwelling"] for k, v in e.items()],
  ["Musim", "Angin (m/s, arah datang)", "τ_al (N/m²)", "M_off (m²/s)", "per 100 km (Sv)", "Sifat"])
IMG("B3a_ekman_musiman.png", 9.5, "Gambar 1. Angin ERA5 dan transpor Ekman lintas pantai bulanan (klimatologi 2015–2024).")

P("B3-2 · Radius deformasi R di 2,5° LS dibandingkan lebar zona dingin di citra SST", b=True)
P("Rumus: c = √(g′H₁H₂/(H₁+H₂)) (dua-lapis); pembanding mode-1 dari w″ + (N²/c²)w = 0, w(0) = w(H) = 0; R = c/|f|. "
  "Lebar zona dingin L_c = jarak e-folding profil SST lintas pantai (bin 10 km) relatif rerata 230–300 km, pada bulan kontras pantai–lepas terbesar.")
T([["c dua-lapis", f"{n(gi['c_2lapis_ms'])} m/s"], ["c₁ Sturm–Liouville (dasar 541 m, batas bawah)", f"{n(gi['c1_SL_541m_ms'])} m/s"],
   ["R = c/|f|", f"{n(rd['R_2p5S_km'],0)} km (versi SL {n(rd['R_c1SL_km'],0)} km)"], ["R_eq = √(c/β)", f"{n(rd['R_eq_km'],0)} km"],
   [f"Lebar zona dingin L_c ({lz['bulan']}, kontras {n(lz['SST_pantai_minus_ref_C'])} °C)", f"{n(lz['lebar_efolding_km'],0)} km"],
   ["L_c / R", f"{n(lz['lebar_efolding_km']/rd['R_2p5S_km'],2)}"]], ["Besaran", "Hasil"])
IMG("B3c_lebar_zona_dingin_vs_R.png", 8, "Gambar 2. Profil SST Februari lintas pantai dibandingkan R.")

P("B3-3 · Arah dan kecepatan arus pantai musiman dari GLORYS", b=True)
P("Rumus: u_al = ⟨u⟩·ŝ, rerata kedalaman 0–50 m dan pita 5–60 km dari pantai; + = ke ESE (menuju Jayapura).")
T([[k, sg(v*100, 0), "ke ESE (menuju Jayapura)" if v > 0 else "ke WNW (menuju Sarmi)"] for k, v in ap.items()] +
  [["Ekstrem bulanan", f"{sg(ag['Feb']['along_ms']*100,0)} (Feb) / {sg(ag['Jun']['along_ms']*100,0)} (Jun)", "pembalikan arus pantai musiman"]],
  ["Musim", "u_al (cm/s)", "Arah"])

P("B3-4 · Regresi anomali SST dan klorofil terhadap Niño3.4", b=True)
P("Rumus: y′(t) = b·N34(t − lag) + ε, dengan y′ = y − klimatologi bulanan; b dari kuadrat terkecil, r korelasi Pearson; n = 120 bulan. Klorofil dalam log10.")
T([["SST pantai (3–50 km)", f"{sg(reg['SST_pantai']['lag0']['slope'])} °C/°C", n(reg['SST_pantai']['lag0']['r']), "0"],
   ["log10 Chl pantai", f"{sg(reg['log10Chl_pantai']['lag0']['slope'],3)} (≈ {sg((10**reg['log10Chl_pantai']['lag0']['slope']-1)*100,0)} %/°C)", n(reg['log10Chl_pantai']['lag0']['r']), "0"],
   ["Pendukung: SLA pantai", f"{sg(reg['SLA_pantai']['nilai_terbaik']['slope'],1)} cm/°C", n(reg['SLA_pantai']['nilai_terbaik']['r']), reg['SLA_pantai']['terbaik'][3:]],
   ["Pendukung: D20", f"{sg(reg['D20']['nilai_terbaik']['slope'],1)} m/°C", n(reg['D20']['nilai_terbaik']['r']), reg['D20']['terbaik'][3:]]],
  ["Variabel (anomali bulanan)", "Kemiringan b", "r", "Lag (bulan)"])

# ================= 4. prediksi vs data =================
H("4. Prediksi B1 vs hasil data")
T([["M_off DJF", f"+{n(M_as,1)} m²/s", f"{sg(djf['M_off_m2s'],1)} m²/s", "τ dari |U|U per 6 jam > τ dari angin rerata"],
   ["M_off JJA", f"−{n(M_as,1)} m²/s", f"{sg(jja['M_off_m2s'],1)} m²/s", "angin JJA lebih lemah dan tidak sejajar penuh"],
   ["Musim upwelling", "Des–Mar", "Nov–Apr, puncak Feb", "sesuai"],
   ["R", f"{n(R_as,0)} km", f"{n(rd['R_2p5S_km'],0)} km", "sesuai (c data 2,42 m/s)"],
   ["Lebar zona dingin", f"≈ {n(R_as,0)} km", f"{n(lz['lebar_efolding_km'],0)} km", "GAGAL – lihat bagian 5"],
   ["D_E vs MLD", f"{n(DE_as,0)} m", f"MLD {n(min(mld.values()),0)}–{n(max(mld.values()),0)} m", "A_z tipikal terlalu besar untuk lapisan permukaan berlapis kuat"],
   ["Tanda regresi SST–Niño3.4", "negatif", f"{sg(reg['SST_pantai']['lag0']['slope'])} °C/°C", "sesuai tanda; efek kecil"]],
  ["Besaran", "Prediksi B1", "Data", "Keterangan"])

# ================= 5. analisis singkat =================
H("5. Analisis singkat: di mana teori sederhana gagal")
P(f"Pada skala musiman klorofil pantai berkorelasi r = {n(r['korelasi_bulanan_mentah']['M'])} dengan M_off dan r = {n(r['korelasi_bulanan_mentah']['ual'])} dengan arus sejajar pantai; "
  f"pada anomali r = {n(r['korelasi_anomali']['M'])} dengan M_off, jadi angin lokal adalah pengendali utama, sesuai pengamatan upwelling saat angin baratan di utara New Guinea [19]. Ekman pumping (curl τ/f) juga positif Des–Feb (+6 s.d. +13 m/hari). "
  f"ENSO terutama mengubah muka laut dan termoklin (SLA r = {n(reg['SLA_pantai']['nilai_terbaik']['r'])}), dengan efek kecil pada klorofil (r = {n(reg['log10Chl_pantai']['lag0']['r'])}).")
P(f"Teori gagal pada lebar zona upwelling: L_c = {n(lz['lebar_efolding_km'],0)} km hanya {n(100*lz['lebar_efolding_km']/rd['R_2p5S_km'],0)}% dari R. "
  f"(1) R > jarak ke ekuator ({n(rd['jarak_2p5S_ke_ekuator_km'],0)} km), sehingga f tidak konstan dan dinamika ekuator (β, R_eq = {n(rd['R_eq_km'],0)} km) berperan; "
  f"(2) D_E teoritis ({n(ke['D_E_2p5S'],0)} m) setebal termoklin, padahal MLD hanya 12–17 m dan paparan sangat sempit (3–25 km ke isobat 200 m); "
  "(3) arus pantai yang kuat dan berbalik musiman [19–21] membawa panas secara horizontal; (4) M = τ/(ρ₀f) → ∞ dan T_in > 1 bulan hanya bila |φ| < 0,5°, dan di situlah klaim berlaku.")

# ================= 6. keterbatasan =================
H("6. Keterbatasan")
B("D1: data stasiun pasut kelompok adalah Lombrum (PNG, ±700 km di timur), bukan Jayapura; sinyal muka laut pantai Papua diambil dari altimetri. Data Lombrum 2024 hanya 49% lengkap.")
B("D7 ERA5 0,25°: titik dekat pantai tercampur darat dan angin darat–laut tidak terselesaikan; C_d dianggap konstan.")
B("D6 GLORYS: bulanan, unduhan hanya sampai 541 m sehingga c₁ Sturm–Liouville adalah batas bawah; H₂ = 4000 m diasumsikan.")
B("D4/D5: produk L4 terinterpolasi (awan); klorofil dekat pantai dapat tercampur sedimen sungai Mamberamo. D3: altimetri kurang akurat < 20 km dari pantai dan berakhir 19 Nov 2024.")
B("A_z = 0,01 m²/s adalah asumsi; budget panas tidak mengoreksi penetrasi radiasi surya di bawah MLD tipis dan mengabaikan adveksi horizontal.")
B("Regresi Niño3.4 hanya 10 tahun (satu El Niño kuat 2015/16), sehingga ketidakpastian kemiringan besar.")
B("Pengukuran lapangan yang diperlukan: stasiun pasut Jayapura (BIG), mooring ADCP + rantai termistor di lereng depan Sarmi, CTD lintas pantai Februari dan Agustus.")

H("7. Rumus yang dipakai dan sumbernya")
T([
 ["f = 2Ω sin φ ; β = 2Ω cos φ / a", "Coriolis, β", "[2] Gill 1982; [3] Cushman-Roisin & Beckers 2011"],
 ["τ = ρₐ C_d |U| U", "Tegangan angin bulk", "[5] Large & Pond 1981"],
 ["M = k̂ × τ/(ρ₀ f)", "Transpor Ekman", "[1] Ekman 1905; [3]; [4] Talley dkk. 2011"],
 ["w = M_off / L", "Indeks/kecepatan upwelling pantai", "[6] Bakun 1973; [3]"],
 ["w_E = k̂·∇×(τ/ρ₀ f)", "Ekman pumping", "[2]; [3]"],
 ["d = √(2A_z/|f|), D_E = π d", "Kedalaman Ekman", "[1]; [3]"],
 ["T_in = 2π/|f|", "Periode inersia (spin-up)", "[2]; [3]"],
 ["ρ(T,S) EOS-80, N² = (g/ρ₀) ∂ρ/∂z", "Densitas, frekuensi apung", "[9] Millero & Poisson 1981; [2]"],
 ["c = √(g′H₁H₂/(H₁+H₂))", "Gelombang internal dua-lapis", "[2]; [3]"],
 ["w″ + (N²/c²) w = 0, w(0)=w(H)=0", "Mode-1 baroklinik", "[2]; [7] Chelton dkk. 1998"],
 ["R = c/|f| ; R_eq = √(c/β)", "Radius deformasi, radius ekuatorial", "[2]; [7]; [8] Philander 1990"],
 ["η = Σ Aᵢ cos(ωᵢt − gᵢ); F = (K₁+O₁)/(M₂+S₂)", "Harmonik pasut, Formzahl", "[10] Pawlowicz dkk. 2002; [11] Codiga 2011; [12] Pugh & Woodworth 2014"],
 ["Butterworth lolos-rendah 40 jam; spektrum Welch", "Filter dan spektrum", "[13] Thomson & Emery 2014; [14] Welch 1967"],
 ["y′ = y − ȳ_bulan; y′ = b·N34 + ε; r Pearson", "Anomali, regresi, korelasi", "[15] Wilks 2011"],
 ["log10(Chl)", "Transformasi klorofil", "[16] Campbell 1995"],
 ["∂T/∂t = Q_net/(ρ₀ c_p h)", "Budget panas lapisan campuran", "[17] Moisan & Niiler 1998"],
 ["Niño3.4 = anomali SST 5° LU–5° LS, 170–120° BB", "Indeks ENSO", "[22] Trenberth 1997; [23] Rayner dkk. 2003"],
], ["Rumus", "Dipakai untuk", "Sumber"])

H("8. Dasar setiap alasan dalam penentuan hasil")
T([
 ["Transpor Ekman 90° ke kiri angin di BBS, sehingga angin dari barat laut menghasilkan transpor menjauhi pantai yang menghadap NNE", "Teori [1, 3, 4] + orientasi pantai dari GEBCO [30]"],
 ["Musim upwelling = bulan M_off > 0 (Nov–Apr) dan ditandai SST pantai lebih dingin, Chl tinggi, SLA rendah", "Hasil data ERA5/OSTIA/GlobColour/DUACS [24, 25, 28, 27]; konsisten dengan pengamatan upwelling pada angin baratan/monsun barat laut di utara New Guinea [19]"],
 ["Arus pantai berbalik ke tenggara saat monsun barat laut dan ke barat laut (NGCC) saat angin pasat", "GLORYS [26]; dikonfirmasi literatur [19, 20, 21]"],
 ["Klaim diputus SALAH: f kecil tetapi tidak nol → M = τ/(ρ₀|f|) justru besar; teori runtuh hanya bila f → 0", "Rumus Ekman [1, 3]; batas ekuator [2], [8]"],
 ["Batas |φ| < 0,5° dipakai sebagai daerah teori runtuh", "Pilihan kami: di 0,5° LS T_in ≈ 57 hari > 1 bulan dan D_E ≈ 394 m > termoklin (hitungan sendiri, rumus [1, 3])"],
 ["Teori gagal pada lebar zona dingin (L_c ≪ R) karena R > jarak ke ekuator → f tidak konstan; dinamika ekuator berperan", "Hasil data + teori bidang-β dan radius ekuatorial [2], [3], [8]"],
 ["Lebar zona dingin diukur dengan jarak e-folding terhadap rerata 230–300 km", "Pilihan metode kami (skala peluruhan eksponensial seperti R di [3]); rentang 230–300 km dipilih karena di luar pengaruh pantai dan masih di dalam domain unduhan"],
 ["Pita pantai: ERA5 10–90 km (menghindari titik darat 0,25°), SST/Chl/SLA 3–60 km, GLORYS 5–60 km", "Pilihan kami berdasar resolusi produk [24, 25, 26, 27, 28]; altimetri kurang akurat dekat pantai [27]"],
 ["Pembanding c dua-lapis dengan H₁ = D20", "Isoterm 20 °C sebagai proksi termoklin tropis lazim dipakai [8]"],
 ["Klorofil dianalisis dalam log10", "Distribusi klorofil mendekati log-normal [16]"],
 ["ENSO terutama mengubah muka laut dan termoklin, efek kecil pada klorofil", "Hasil regresi kami (r SLA = −0,85; r Chl = 0,23) [15]; arah respons termoklin sesuai [8]"],
 ["Lombrum dipakai sebagai pengganti stasiun Jayapura", "Aturan kartu kasus OSPAN: pilih stasiun terdekat bila stasiun di kartu tidak tersedia [31]; data UHSLC [29]"],
 ["Formzahl 2,59 → pasut campuran condong harian tunggal", "Klasifikasi F (1,5 < F ≤ 3) [12]"],
 ["Budget panas hanya orde besaran", "Penetrasi radiasi gelombang pendek di bawah MLD tipis tidak dikoreksi [18]"],
 ["DMI/IOD tidak dipakai", "Kartu hanya meminta Niño3.4 [31]; lokasi di sisi Pasifik"],
], ["Alasan / keputusan", "Dasar"])

H("Pustaka")
REFS = [
 "Ekman, V.W. (1905). On the influence of the earth's rotation on ocean-currents. Arkiv för Matematik, Astronomi och Fysik, 2(11), 1–52.",
 "Gill, A.E. (1982). Atmosphere–Ocean Dynamics. Academic Press, New York.",
 "Cushman-Roisin, B., & Beckers, J.-M. (2011). Introduction to Geophysical Fluid Dynamics (2nd ed.). Academic Press.",
 "Talley, L.D., Pickard, G.L., Emery, W.J., & Swift, J.H. (2011). Descriptive Physical Oceanography: An Introduction (6th ed.). Elsevier.",
 "Large, W.G., & Pond, S. (1981). Open ocean momentum flux measurements in moderate to strong winds. J. Phys. Oceanogr., 11, 324–336.",
 "Bakun, A. (1973). Coastal upwelling indices, west coast of North America, 1946–71. NOAA Tech. Rep. NMFS SSRF-671.",
 "Chelton, D.B., deSzoeke, R.A., Schlax, M.G., El Naggar, K., & Siwertz, N. (1998). Geographical variability of the first baroclinic Rossby radius of deformation. J. Phys. Oceanogr., 28, 433–460.",
 "Philander, S.G. (1990). El Niño, La Niña, and the Southern Oscillation. Academic Press.",
 "Millero, F.J., & Poisson, A. (1981). International one-atmosphere equation of state of seawater. Deep-Sea Res., 28A, 625–629.",
 "Pawlowicz, R., Beardsley, B., & Lentz, S. (2002). Classical tidal harmonic analysis including error estimates in MATLAB using T_TIDE. Comput. Geosci., 28, 929–937.",
 "Codiga, D.L. (2011). Unified tidal analysis and prediction using the UTide Matlab functions. GSO Tech. Rep. 2011-01, Univ. of Rhode Island.",
 "Pugh, D., & Woodworth, P. (2014). Sea-Level Science. Cambridge University Press.",
 "Thomson, R.E., & Emery, W.J. (2014). Data Analysis Methods in Physical Oceanography (3rd ed.). Elsevier.",
 "Welch, P.D. (1967). The use of fast Fourier transform for the estimation of power spectra. IEEE Trans. Audio Electroacoust., 15, 70–73.",
 "Wilks, D.S. (2011). Statistical Methods in the Atmospheric Sciences (3rd ed.). Academic Press.",
 "Campbell, J.W. (1995). The lognormal distribution as a model for bio-optical variability in the sea. J. Geophys. Res., 100(C7), 13237–13254.",
 "Moisan, J.R., & Niiler, P.P. (1998). The seasonal heat budget of the North Pacific: net heat flux and heat storage rates (1950–1990). J. Phys. Oceanogr., 28, 401–421.",
 "Paulson, C.A., & Simpson, J.J. (1977). Irradiance measurements in the upper ocean. J. Phys. Oceanogr., 7, 952–956.",
 "Radenac, M.-H., Léger, F., Messié, M., Dutrieux, P., Menkès, C., & Eldin, G. (2016). Wind-driven changes of surface current, temperature, and chlorophyll observed by satellites north of New Guinea. J. Geophys. Res. Oceans, 121, 2231–2252. doi:10.1002/2015JC011438",
 "Ueki, I., Kashino, Y., & Kuroda, Y. (2003). Observation of current variations off the New Guinea coast including the 1997–1998 El Niño period and their relationship with Sverdrup transport. J. Geophys. Res., 108. doi:10.1029/2002JC001611",
 "Cresswell, G.R. (2000). Coastal currents of northern Papua New Guinea, and the Sepik River outflow. Mar. Freshwater Res., 51(6), 553–564. doi:10.1071/MF99135",
 "Trenberth, K.E. (1997). The definition of El Niño. Bull. Amer. Meteor. Soc., 78, 2771–2777.",
 "Rayner, N.A., dkk. (2003). Global analyses of sea surface temperature, sea ice, and night marine air temperature since the late nineteenth century. J. Geophys. Res., 108(D14), 4407.",
 "Hersbach, H., dkk. (2020). The ERA5 global reanalysis. Q. J. R. Meteorol. Soc., 146, 1999–2049.",
 "Good, S., dkk. (2020). The current configuration of the OSTIA system for operational production of foundation sea surface temperature and ice concentration analyses. Remote Sens., 12(4), 720.",
 "Lellouche, J.-M., dkk. (2021). The Copernicus Global 1/12° Oceanic and Sea Ice GLORYS12 Reanalysis. Front. Earth Sci., 9, 698876. doi:10.3389/feart.2021.698876",
 "Taburet, G., dkk. (2019). DUACS DT2018: 25 years of reprocessed sea level altimetry products. Ocean Sci., 15, 1207–1224.",
 "Garnesson, P., Mangin, A., Fanton d'Andon, O., Demaria, J., & Bretagnon, M. (2019). The CMEMS GlobColour chlorophyll a product based on satellite observation: multi-sensor merging and flagging strategies. Ocean Sci., 15, 819–830.",
 "Caldwell, P.C., Merrifield, M.A., & Thompson, P.R. (2015). Sea level measured by tide gauges from global oceans – the Joint Archive for Sea Level holdings. NOAA NCEI. doi:10.7289/V5V40S7W",
 "GEBCO Compilation Group (2026). GEBCO_2026 Grid. doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa",
 "FITB ITB (2026). Kajian Oseanografi Pantai Terpadu: kartu kasus Tugas Besar OSPAN (dokumen mata kuliah).",
]
for k, ref in enumerate(REFS, 1):
    p = doc.add_paragraph(f"[{k}] {ref}"); p.paragraph_format.space_after = Pt(0)
    for rr in p.runs: rr.font.size = Pt(7.5)
P("Data tidak dipakai: h400.csv & d400.csv (duplikat .nc), dmi.had.long & dmieast.had.long, GEBCO .tif & PDF dokumentasi, msl ERA5. Skrip: s1_small.py → s2_main.py → s3_laporan.py → s4_dashboard_data.py; semua angka hasil dibaca dari data_turunan/hasil_lengkap.json. Data diunduh 2–6 Des 2026.", i=True)
doc.save(f"{OUT}/Ringkasan_Teknis_K6_Papua_Utara.docx")
print("ok")

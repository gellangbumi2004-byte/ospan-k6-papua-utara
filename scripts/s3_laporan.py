"""Susun ringkasan teknis K6 (docx) dari hasil_lengkap.json + gambar."""
import sys, json
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = sys.argv[1]
r = json.load(open(f"{OUT}/data_turunan/hasil_lengkap.json"))
F = f"{OUT}/figs"
e = r["ekman_musim"]; djf = e["DJF (monsun barat laut)"]; jja = e["JJA (monsun tenggara)"]
mam = e["MAM (peralihan I)"]; son = e["SON (peralihan II)"]
rd = r["radius_deformasi"]; gi = r["gelombang_internal"]; lz = r["lebar_zona_dingin"]
reg = r["regresi_nino"]; ke = r["kedalaman_ekman_m"]; ap = r["arus_pantai_musim"]
f0 = r["konstanta"]["f_2p5S"]

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(9.5)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(1.6); s.top_margin = s.bottom_margin = Cm(1.4)

def H(t, l=1): doc.add_heading(t, level=l)
def P(t, b=False):
    p = doc.add_paragraph(); run = p.add_run(t); run.bold = b; return p
def B(t): doc.add_paragraph(t, style="List Bullet")
def IMG(fn, w=16, cap=None):
    doc.add_picture(f"{F}/{fn}", width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if cap:
        c = doc.add_paragraph(cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.runs[0].italic = True; c.runs[0].font.size = Pt(8.5)
def T(rows, header, widths=None):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Light Grid Accent 1"
    for i, h in enumerate(header): t.rows[0].cells[i].text = h
    for row in rows:
        cs = t.add_row().cells
        for i, v in enumerate(row): cs[i].text = str(v)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for rr in p.runs: rr.font.size = Pt(8.5)
    doc.add_paragraph()

doc.add_heading("Pantai Utara Papua: Upwelling Dekat Ekuator?", 0)
P("Ringkasan Teknis Kelompok 6 · OSPAN Tugas Besar · Lokasi Sarmi–Jayapura (138–141° BT; 0–3° LS) · Januari 2015–Desember 2024")

H("Ringkasan untuk pemangku kepentingan (DKP Provinsi Papua)")
P("Pantai utara Papua memang punya musim upwelling, tetapi waktunya terbalik dari yang biasa dikenal di selatan Jawa. "
  "Air dingin dan subur naik ke permukaan pada Desember–Maret, saat angin musim barat bertiup dari barat laut menyusuri pantai. "
  "Puncaknya Februari: klorofil di perairan pantai naik sekitar empat kali lipat dibanding Agustus, dan suhu laut dekat pantai lebih dingin "
  "sekitar setengah derajat dibanding laut lepas. Pada Juni–Oktober angin berbalik dari timur–tenggara, arus pantai kuat mengalir ke barat laut, "
  "dan perairan pantai menjadi miskin hara. Musim ini bisa diprakirakan: kalender angin monsun memberi waktunya, "
  "sedangkan El Niño–La Niña terutama menggeser muka laut dan kedalaman lapisan air dingin, dengan pengaruh kecil pada kesuburan. Indikator yang perlu dipantau sejak Oktober–November: "
  "arah angin (mulai berbalik ke barat laut), suhu permukaan laut dekat pantai, citra klorofil, dan indeks Niño3.4.")

H("Data yang dipakai dan tidak dipakai")
T([
 ["D1", "UHSLC FD #400 h400.nc (jam) & d400.nc (harian)", "Dipakai terbatas", "Bukan Jayapura: stasiun Lombrum, P. Manus PNG (2,04° LS; 147,38° BT), ±700 km di timur. Dipakai sebagai stasiun pembanding regional (harmonik pasut, residu). Kelengkapan 2015–2024: 89%; 2024 hanya 49%."],
 ["D1", "h400.csv, d400.csv", "Tidak", "Duplikat isi .nc."],
 ["D3", "CMEMS SEALEVEL_GLO_PHY_L4_MY_008_047, DUACS 0,125° harian (sla, adt, ugos, vgos)", "Dipakai", "Siklus musiman & regresi Niño3.4. Data berakhir 19 Nov 2024."],
 ["D4", "CMEMS SST_GLO_SST_L4_REP_OBSERVATIONS_010_011 (OSTIA 0,05° harian)", "Dipakai", "Peta zona dingin, lebar zona dingin, regresi Niño3.4."],
 ["D5", "CMEMS OCEANCOLOUR_GLO_BGC_L4_MY_009_104 (4 km bulanan)", "Dipakai", "Indikator kesuburan; regresi Niño3.4."],
 ["D6", "CMEMS GLOBAL_MULTIYEAR_PHY_001_030 (GLORYS12 bulanan, 0–541 m)", "Dipakai", "Arus pantai, MLD, D20, N², c₁."],
 ["D7", "ERA5 single levels 6-jam (u10, v10, msl, ssr, str, slhf, sshf) 2015–2019 & 2020–2024", "Dipakai", "Tegangan angin → Ekman; fluks panas untuk budget. msl tidak dipakai di hitungan wajib."],
 ["D8", "GEBCO 2026 (.nc)", "Dipakai (pendukung)", "Orientasi garis pantai & lebar paparan. File .tif dan 2 PDF dokumentasi tidak dipakai."],
 ["D10", "nino34.long.anom.csv (PSL)", "Dipakai", "Regresi wajib."],
 ["D10", "dmi.had.long.csv, dmieast.had.long.csv", "Tidak", "Kartu hanya meminta Niño3.4; pantai utara Papua berada di sisi Pasifik."],
], ["Kode", "Dataset", "Status", "Alasan / catatan"])

H("B1 · Konsep dan prediksi dari teori")
P("Mekanisme: angin sejajar pantai → transpor Ekman lintas pantai M = τ/(ρ₀|f|) → bila menjauhi pantai, air bawah naik (upwelling) dalam pita selebar orde radius deformasi R = c/|f|. "
  f"Garis pantai Sarmi–Jayapura (dari GEBCO) berorientasi ±20° di selatan arah timur (azimut {r['sumbu_pantai']['along_bearing_deg']}°), laut di arah NNE ({r['sumbu_pantai']['offshore_bearing_deg']}°). "
  "Di belahan bumi selatan transpor Ekman 90° ke KIRI arah angin. Angin bertiup ke ESE (angin dari barat laut, musim barat) → transpor ke NNE = menjauhi pantai = upwelling. "
  "Angin bertiup ke WNW (dari timur–tenggara, musim timur) → transpor ke SSW = menuju pantai = downwelling.")
P(f"Prediksi kuantitatif (dikunci sebelum melihat data): f(2,5° LS) = 2Ω sin φ = {f0:.2e} s⁻¹; dengan angin tipikal 4 m/s (τ ≈ 0,025 N/m²) → M ≈ 0,025/(1025×6,36×10⁻⁶) ≈ 3,8 m²/s per meter pantai. "
  "Dengan c ≈ 2,5 m/s (mode-1 baroklinik tipikal Pasifik barat) → R ≈ 390 km; jadi zona dingin diprediksi lebar (ratusan km) dan R lebih besar dari jarak ke ekuator (278 km). "
  f"Kedalaman Ekman D_E = π√(2A_z/|f|) ≈ {ke['D_E_2p5S']:.0f} m (A_z = 0,01 m²/s), sedangkan waktu spin-up 2π/|f| ≈ {ke['spinup_inertial_days_2p5S']} hari, masih lebih pendek dari satu musim.")

H("B2 · Pengolahan data")
B("Semua data dipotong ke 2015–2024 dan domain 138–141° BT, 0–3° LS (Lombrum di luar domain). Angka dihitung otomatis oleh skrip s1_small.py, s2_main.py, dan s3_laporan.py.")
B("Pasut: kendali mutu (nilai fill dan spike > 5 MAD), harmonik UTide 12 konstituen, residu = observasi − prediksi.")
B("Garis pantai: regresi garis tepi daratan GEBCO; pita pantai didefinisikan berdasar jarak tegak lurus garis itu (ERA5: 10–90 km; SST, Chl, SLA: 3–60 km; lepas pantai: 150–300 km).")
B("τ = ρₐC_d|U|U (ρₐ = 1,22 kg/m³, C_d = 1,3×10⁻³) dari ERA5 6-jam, lalu dirata-rata bulanan. Klimatologi bulanan dan anomali (dikurangi klimatologi) untuk semua deret.")
B("Chl dianalisis dalam log10 (distribusi log-normal). Regresi kuadrat terkecil anomali bulanan terhadap Niño3.4 dengan lag 0–6 bulan.")

H("B3 · Hitungan wajib")
P("1) Transpor Ekman sejajar pantai dengan f di 2,5° LS per musim angin", b=True)
T([[k, f"{v['wind_speed_ms']} dari {v['wind_from_deg']:.0f}°", f"{v['tau_along']:+.4f}", f"{v['M_off_m2s']:+.2f}",
    f"{v['M_off_per100km_Sv']:+.2f}", "upwelling" if v['M_off_m2s'] > 0 else "downwelling"] for k, v in e.items()],
  ["Musim", "Angin (m/s, arah datang)", "τ sejajar pantai (N/m², + ke ESE)", "M lintas pantai (m²/s, + ke laut)", "per 100 km pantai (Sv)", "Sifat"])
IMG("B3a_ekman_musiman.png", 10, "Gambar 1. Angin ERA5 dan transpor Ekman lintas pantai bulanan (klimatologi 2015–2024).")
P(f"2) R di 2,5° LS dibanding lebar zona dingin di citra SST", b=True)
P(f"Dari profil T–S GLORYS (60–200 km lepas pantai): N² maksimum {gi['N2_max_s2']:.1e} s⁻² di {gi['z_N2max_m']:.0f} m; D20 = {gi['H1_D20_m']} m; g′ = {gi['gprime']} m/s². "
  f"Kecepatan gelombang dua-lapis c = √(g′H₁H₂/(H₁+H₂)) = {gi['c_2lapis_ms']} m/s (mode-1 Sturm–Liouville dengan dasar terpotong 541 m: {gi['c1_SL_541m_ms']} m/s, batas bawah). "
  f"R = c/|f| = {rd['R_2p5S_km']:.0f} km (versi SL: {rd['R_c1SL_km']:.0f} km); radius ekuatorial √(c/β) = {rd['R_eq_km']:.0f} km. "
  f"Lebar zona dingin terukur (e-folding profil SST {lz['bulan']}, kontras pantai {lz['SST_pantai_minus_ref_C']} °C) = {lz['lebar_efolding_km']:.0f} km, yaitu ±{lz['lebar_efolding_km']/rd['R_2p5S_km']*100:.0f}% dari R.")
IMG("B3b_peta_sst_angin_musiman.png", 10, "Gambar 2. Anomali SST musiman OSTIA dan angin ERA5. Zona dingin menempel di pantai pada DJF.")
IMG("B3c_lebar_zona_dingin_vs_R.png", 8.5, "Gambar 3. Profil SST lintas pantai (Februari) dibandingkan R.")
P("3) Arah dan kecepatan arus pantai musiman dari GLORYS (rerata 0–50 m, 5–60 km dari pantai)", b=True)
T([[k, f"{v*100:+.0f}", "ke ESE (menuju Jayapura)" if v > 0 else "ke WNW (menuju Sarmi)"] for k, v in ap.items()],
  ["Musim", "u sejajar pantai (cm/s)", "Arah"])
P("Arus Pantai New Guinea (NGCC) mengalir ke barat laut kuat (puncak −67 cm/s pada Juni) selama musim timur, lalu berbalik ke tenggara pada Desember–Maret (puncak +31 cm/s Februari). "
  "Pembalikan ini searah dengan tegangan angin sejajar pantai.")
P("4) Regresi anomali SST dan klorofil terhadap Niño3.4", b=True)
T([["SST pantai", f"{reg['SST_pantai']['lag0']['slope']:+.2f} °C/°C", reg['SST_pantai']['lag0']['r'], "lag 0"],
   ["log10 Chl pantai", f"{reg['log10Chl_pantai']['lag0']['slope']:+.3f} (≈ +{(10**reg['log10Chl_pantai']['lag0']['slope']-1)*100:.0f}%/°C)", reg['log10Chl_pantai']['lag0']['r'], "lag 0"],
   ["SLA pantai", f"{reg['SLA_pantai']['nilai_terbaik']['slope']:+.1f} cm/°C", reg['SLA_pantai']['nilai_terbaik']['r'], reg['SLA_pantai']['terbaik']],
   ["D20 (GLORYS)", f"{reg['D20']['nilai_terbaik']['slope']:+.1f} m/°C", reg['D20']['nilai_terbaik']['r'], reg['D20']['terbaik']],
   ["M lintas pantai", f"{reg['M_off']['lag0']['slope']:+.2f} m²/s/°C", reg['M_off']['lag0']['r'], "lag 0"]],
  ["Variabel (anomali bulanan)", "Kemiringan", "r", "Lag Niño3.4 terbaik"])

H("B4 · Analisis")
P("(a) Prediksi vs data", b=True)
T([["M lintas pantai DJF", "≈ +3,8 m²/s", f"{djf['M_off_m2s']:+.1f} m²/s", "angin DJF lebih kencang dari asumsi (3,9 m/s rata-rata vektor; rata-rata τ lebih besar karena |U|U)"],
   ["Musim upwelling", "musim angin dari barat laut", "Des–Apr (M > 0), puncak Feb", "sesuai"],
   ["R", "≈ 390 km", f"{rd['R_2p5S_km']:.0f} km", "sesuai (c dari data 2,42 m/s)"],
   ["Lebar zona dingin", "orde R (ratusan km)", f"{lz['lebar_efolding_km']:.0f} km", "GAGAL: 4–5× lebih sempit"],
   ["Kedalaman Ekman", f"≈ {ke['D_E_2p5S']:.0f} m", f"MLD GLORYS 12–17 m; D20 ≈ 175 m", "lapisan Ekman teoritis menembus seluruh lapisan campuran"]],
  ["Besaran", "Prediksi H3 (teori)", "Data", "Selisih / penjelasan"])
P("(b) Memisahkan forcing", b=True)
P(f"Pada skala musiman, klorofil pantai berkorelasi r = {r['korelasi_bulanan_mentah']['M']} dengan transpor Ekman lintas pantai dan r = {r['korelasi_bulanan_mentah']['ual']} dengan arus sejajar pantai; "
  f"pada anomali (setelah siklus musiman dibuang) korelasinya tetap r = {r['korelasi_anomali']['M']} dengan Ekman. Jadi angin lokal adalah penggerak utama waktu musim. "
  f"Ekman pumping lepas pantai dari curl τ/f juga positif pada DJF (+6 sampai +13 m/hari, Des–Feb), sehingga upwelling pantai dan pumping saling menguatkan. "
  f"Komponen jarak jauh (remote) terlihat pada skala antartahun: D20 dan SLA lebih berkorelasi dengan Niño3.4 (r = {reg['D20']['nilai_terbaik']['r']}, {reg['SLA_pantai']['nilai_terbaik']['r']}) "
  f"daripada dengan angin lokal (r Niño3.4–M = {reg['M_off']['lag0']['r']}). Saat El Niño termoklin Pasifik barat mendangkal ({reg['D20']['nilai_terbaik']['slope']:+.0f} m per °C), muka laut turun "
  f"({reg['SLA_pantai']['nilai_terbaik']['slope']:+.1f} cm/°C), SST pantai mendingin ({reg['SST_pantai']['lag0']['slope']:+.2f} °C/°C), sehingga air yang di-upwelling sedikit lebih dingin; namun hubungan klorofil–Niño3.4 lemah (r ≈ 0,2). "
  f"Residu muka laut stasiun Lombrum berkorelasi r = {r['korelasi_sla_pantai_vs_lombrum']['r']} dengan SLA pantai Papua, menandakan sinyal ENSO regional yang koheren.")
P("Budget panas lapisan campuran (orde besaran): Q_net ERA5 pada Jan–Feb ≈ +55 W/m² memanaskan lapisan campuran 12 m sekitar +2,9 °C/bulan, padahal SST pantai justru turun 0,1–0,4 °C/bulan. "
  "Selisih ≈ −3 °C/bulan harus dipasok oleh proses laut (adveksi vertikal/upwelling, entrainment, dan penetrasi radiasi gelombang pendek di bawah MLD yang tipis). Angka ini kasar karena penetrasi radiasi tidak dikoreksi.")
P("(c) Uji klaim", b=True)
P("Klaim: “Dekat ekuator tidak mungkin terjadi upwelling Ekman karena gaya Coriolis hampir nol.” Putusan: SALAH (benar hanya tepat di ekuator).", b=True)
B(f"Bukti 1 · Teori: f di 2,5° LS = {f0:.2e} s⁻¹ memang kecil (≈ 1/5 nilai di 12° LS), tetapi karena M = τ/(ρ|f|), f kecil justru membuat transpor Ekman per satuan tegangan angin lebih BESAR. Hanya di ±0,5° dari ekuator teori Ekman runtuh.")
B(f"Bukti 2 · Data angin & SST: pada DJF transpor Ekman menjauhi pantai {djf['M_off_m2s']:+.1f} m²/s (≈ {djf['M_off_per100km_Sv']} Sv per 100 km pantai), bersamaan dengan SST pantai {abs(r['sst_beda_pantai_minus_lepas']['Feb'])} °C lebih dingin dari laut lepas (Gambar 2–3).")
B(f"Bukti 3 · Klorofil & muka laut: Chl pantai Februari {r['chl_pantai_klim_mgm3']['Feb']} mg/m³ vs Agustus {r['chl_pantai_klim_mgm3']['Agu']} mg/m³ (≈ 4,5×); SLA pantai terendah pada Februari ({r['sla_pantai_klim_cm']['Feb']} cm), ciri upwelling pantai.")
P("(d) Di mana teori sederhana gagal", b=True)
P(f"Teori Ekman–Kelvin klasik memprediksi zona upwelling selebar orde R ≈ {rd['R_2p5S_km']:.0f} km. Data SST menunjukkan lebar hanya ≈ {lz['lebar_efolding_km']:.0f} km. Penyebabnya: "
  f"(1) R lebih besar dari jarak ke ekuator ({rd['jarak_2p5S_ke_ekuator_km']:.0f} km) sehingga asumsi f konstan (bidang-f) tidak berlaku; dinamika ekuator (β, radius ekuatorial {rd['R_eq_km']:.0f} km) mengambil alih. "
  f"(2) Lapisan Ekman teoritis (~{ke['D_E_2p5S']:.0f} m) jauh lebih tebal dari MLD (12–17 m) dan setebal termoklin, sehingga upwelling terjadi pada lapisan dangkal dekat pantai di atas paparan sempit (3–25 km) dan lereng curam. "
  "(3) Arus pantai NGCC yang kuat dan berbalik musiman membawa air secara horizontal, sehingga keseimbangan 2-D (angin ↔ Ekman) tidak lengkap; front SST juga terpengaruh adveksi dan pumping. "
  "(4) Teori Ekman tunak butuh waktu spin-up ≈ 11 hari, singkat di 2,5° LS tetapi menjadi > 1 bulan di < 0,5° LS.")

H("B5 · Rekomendasi")
B("Musim ikan pelagis: Desember–April (puncak Januari–Maret). Juni–Oktober bukan musim upwelling.")
B("Prakiraan: mulai Oktober–November pantau (i) pembalikan angin ke barat laut (ERA5/BMKG), (ii) SST pantai OSTIA turun > 0,3 °C di bawah laut lepas, (iii) klorofil > 0,4 mg/m³, (iv) prakiraan Niño3.4 sebagai penyesuai kecil (El Niño: SST pantai sedikit lebih dingin, muka laut turun; efek pada klorofil lemah, r ≈ 0,2).")
B("Keterbatasan: stasiun pasut di data adalah Lombrum (PNG), bukan Jayapura; GLORYS hanya sampai 541 m dan bulanan; ERA5 0,25° terkontaminasi darat dekat pantai; Chl L4 terisi celah awan; SLA altimetri kurang akurat < 20 km dari pantai; budget panas belum mengoreksi penetrasi radiasi.")
B("Pengukuran lapangan yang diperlukan: stasiun pasut Jayapura (BIG) untuk sinyal muka laut pantai; mooring ADCP + rantai termistor di lereng depan Sarmi untuk upwelling dan NGCC; CTD lintas pantai pada Februari dan Agustus; stasiun cuaca pantai.")

H("Reprodusibilitas")
P("Skrip: s1_small.py, s2_main.py, s3_laporan.py. Data turunan (CSV/NetCDF/JSON) dan gambar ada di folder kelompok6/. Tanggal unduh data dari atribut file: CMEMS 6 Des 2026; UHSLC 2 Des 2026; GEBCO 6 Des 2026. "
  "Referensi metode: Ekman (1905); Gill (1982) Atmosphere–Ocean Dynamics; Pawlowicz dkk. (2002) T_TIDE/UTide (Codiga 2011); Kuroda (2000) tentang NGCC dan Ueki dkk. (2003) tentang pembalikan arus pantai New Guinea perlu dicek ulang sebelum dikutip.")
doc.save(f"{OUT}/Ringkasan_Teknis_K6_Papua_Utara.docx")
print("ok")

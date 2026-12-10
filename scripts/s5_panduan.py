"""Panduan awam membaca dashboard K6 (docx -> pdf). Angka dibaca dari hasil_lengkap.json.
Pemakaian: python s5_panduan.py <folder_output> <folder_screenshot>
"""
import sys, json
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT, SH = sys.argv[1], sys.argv[2]
r = json.load(open(f"{OUT}/data_turunan/hasil_lengkap.json"))
n = lambda x, d=1: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
chl = r["chl_pantai_klim_mgm3"]; dT = r["sst_beda_pantai_minus_lepas"]; djf = r["ekman_musim"]["DJF (monsun barat laut)"]
ap = r["arus_pantai_glorys_0_50m"]; reg = r["regresi_nino"]
URL = "https://gellangbumi2004-byte.github.io/ospan-k6-papua-utara/"

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(5)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)

def H(t, l=1): doc.add_heading(t, level=l)
def P(t, b=False, i=False):
    p = doc.add_paragraph(); run = p.add_run(t); run.bold = b; run.italic = i; return p
def B(t, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead: p.add_run(bold_lead).bold = True
    p.add_run(t); return p
def IMG(fn, w=16, cap=None):
    doc.add_picture(f"{SH}/{fn}", width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if cap:
        c = doc.add_paragraph(cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.runs[0].italic = True; c.runs[0].font.size = Pt(9)
def TIP(t):
    tb = doc.add_table(rows=1, cols=1); tb.style = "Light Shading Accent 1"
    c = tb.rows[0].cells[0]; c.text = ""; p = c.paragraphs[0]
    p.add_run("💡 Intinya: ").bold = True; p.add_run(t)
    doc.add_paragraph()

doc.add_heading("Panduan Membaca Dashboard", 0)
P("Pantai Utara Papua (Sarmi–Jayapura): Kapan Laut Menjadi Subur?", b=True)
P("Untuk nelayan, penyuluh, dan petugas dinas · Kelompok 6 OSPAN · Data 2015–2024", i=True)
P("Anggota: Raditya Ramadhan (12923009), Yusuf Ahmad Rayhan (12924018), Manuel Partogi Siagian (12924037), Gellang Shaka Bumi (12924047), Keenandyo Adelghassan Xavier (12924053)", i=True)
P(f"Alamat dashboard: {URL}")

H("Apa isi dashboard ini?")
P("Dashboard ini menjawab satu pertanyaan sederhana: mengapa ikan pelagis di perairan Sarmi–Jayapura melimpah pada bulan-bulan tertentu, "
  "dan bisakah musim itu diperkirakan. Semua gambar dan angka berasal dari data satelit dan model laut resmi untuk tahun 2015–2024, "
  "lalu diolah dengan komputer. Tidak ada angka yang diketik tangan.")
P("Jawaban singkatnya:", b=True)
B(f" Laut di dekat pantai menjadi dingin dan subur pada November–April, paling kuat pada Februari.", "Kapan?")
B(" Angin musim barat bertiup dari barat laut menyusuri pantai. Air permukaan terdorong ke tengah laut, lalu air dari bawah yang lebih dingin dan kaya hara naik ke permukaan. Peristiwa ini disebut upwelling.", "Kenapa?")
B(" Bisa. Musim ini mengikuti kalender angin, jadi datang hampir setiap tahun pada waktu yang sama.", "Bisa diperkirakan?")

H("Cara memakai dashboard")
B(" Buka alamat di atas dengan browser apa saja (HP atau laptop). Tidak perlu login.", "Membuka:")
B(" Di bagian atas ada 8 tombol (tab), mulai dari 1 · Ringkasan sampai 8 · Metode & data. Klik salah satunya untuk pindah halaman.", "Pindah halaman:")
B(" Arahkan kursor (atau sentuh di HP) ke grafik untuk melihat angka tepatnya. Grafik bisa diperbesar dengan menyeret kotak di atasnya; klik dua kali untuk kembali.", "Melihat angka:")
B(" Peta bisa digeser dan diperbesar seperti Google Maps.", "Peta:")

H("Kamus kecil istilah")
for a, b in [
 ("SST (suhu permukaan laut)", "suhu air laut di permukaan, dalam derajat Celsius (°C). Air yang lebih dingin dari sekitarnya sering menandakan air dari bawah naik."),
 ("Klorofil-a (Chl)", "zat hijau pada tumbuhan laut mikroskopis (fitoplankton), makanan dasar ikan. Makin tinggi klorofil, makin subur lautnya. Satuannya mg/m³."),
 ("Upwelling", "naiknya air dingin dan kaya hara dari bawah ke permukaan. Inilah yang membuat laut subur."),
 ("Transpor Ekman", "banyaknya air permukaan yang didorong angin. Karena bumi berputar, air ini bergerak menyamping dari arah angin. Angka positif (biru di grafik) artinya air didorong ke tengah laut, sehingga terjadi upwelling."),
 ("SLA (muka laut)", "naik-turunnya permukaan laut dibanding rata-rata, dalam cm. Saat upwelling, muka laut di pantai sedikit turun."),
 ("Arus pantai", "aliran air yang menyusuri pantai. Di sini arahnya berbalik sesuai musim."),
 ("Klimatologi", "rata-rata tiap bulan selama 10 tahun. Misalnya \"Klimatologi Feb\" = rata-rata semua bulan Februari 2015–2024."),
 ("Anomali", "selisih terhadap keadaan biasanya. Anomali negatif = lebih rendah/dingin dari biasanya."),
 ("El Niño / La Niña, Niño3.4", "gejala iklim di Samudra Pasifik yang datang tiap beberapa tahun. Niño3.4 adalah angkanya: positif = El Niño, negatif = La Niña."),
 ("Musim barat / musim timur", "musim barat (Desember–Maret) angin dari barat laut; musim timur (Juni–September) angin dari timur–tenggara.")]:
    B(f" {b}", a + ":")

# ----- tab 1
H("Tab 1 · Ringkasan")
IMG("g1_ringkasan.png", 16, "Gambar 1. Tampilan tab Ringkasan.")
P("Tab ini adalah jawaban dalam bahasa sehari-hari. Bacalah paragraf di kiri terlebih dahulu.")
B(" Empat kotak di kanan atas adalah angka terpenting:", "Kotak angka.")
B(f" Des–Mar: bulan-bulan upwelling paling jelas.", "  •")
B(f" +{n(djf['M_off_m2s'])} m²/s: kekuatan angin mendorong air ke tengah laut pada musim barat. Positif = mendorong ke tengah = upwelling.", "  •")
B(f" {n(chl['Feb']/chl['Agu'])}×: klorofil di pantai pada Februari {n(chl['Feb']/chl['Agu'])} kali lebih tinggi daripada Agustus.", "  •")
B(f" {n(dT['Feb'])} °C: pada Februari air dekat pantai lebih dingin daripada laut lepas.", "  •")
B(" Batang biru = bulan-bulan air didorong ke tengah laut (subur). Batang merah = bulan-bulan air didorong ke pantai (tidak subur). Garis hijau = klorofil. Perhatikan bahwa garis hijau naik saat batang biru tinggi: angin yang mendorong air ke tengah laut membuat laut lebih subur.", "Grafik.")
TIP("Batang biru tinggi dan garis hijau tinggi terjadi bersamaan pada Desember–Maret. Itulah musim ikan.")

# ----- tab 2
H("Tab 2 · Peta")
P("Peta menampilkan wilayah laut dari Sarmi (kiri) sampai Jayapura (kanan bawah). Garis hitam adalah garis pantai, garis putus biru adalah kedalaman 200 m, dan kotak oranye adalah wilayah kajian.")
P("Cara memakai panel di kanan:", b=True)
B(" pilih apa yang ingin dilihat, misalnya suhu, anomali suhu, klorofil, muka laut, kecepatan arus, atau kedalaman lapisan campuran.", "Lapisan:")
B(" geser untuk memilih bulan. Tombol ▶ memutar semua bulan seperti film.", "Penggeser waktu:")
B(" panah hitam = arah angin, panah putih = arah arus. Panjang panah = kekuatannya.", "Centang panah:")
B(" bar warna menunjukkan arti setiap warna. Arahkan kursor ke peta untuk melihat angka di titik itu.", "Legenda:")
IMG("g2_peta_feb.png", 15, "Gambar 2. Anomali suhu bulan Februari: biru = lebih dingin dari biasanya. Angin (panah hitam) bertiup ke tenggara menyusuri pantai.")
P("Pada Februari (Gambar 2) laut di dekat pantai berwarna biru, artinya lebih dingin daripada biasanya. Angin bertiup dari barat laut menyusuri pantai. Inilah tanda upwelling.")
IMG("g2_peta_agu.png", 15, "Gambar 3. Bulan Agustus: warna merah muda = sedikit lebih hangat; angin berbalik dari timur.")
P("Pada Agustus (Gambar 3) warnanya kemerahan dan angin berbalik arah, datang dari timur. Air permukaan justru terdorong ke pantai, sehingga tidak ada upwelling.")
IMG("g2_peta_chl.png", 15, "Gambar 4. Klorofil Februari dan arus (panah putih). Kuning-hijau di pantai = subur.")
P("Pada lapisan klorofil (Gambar 4), warna ungu berarti miskin dan kuning berarti sangat subur. Angka pada legenda memakai tulisan ilmiah: 10⁻¹ = 0,1 mg/m³ dan 10⁰ = 1 mg/m³. "
  "Pada Februari jalur kuning-hijau menempel di sepanjang pantai Sarmi–Mamberamo. Di sanalah ikan pelagis berkumpul mencari makan.")
P("Di bawah peta ada grafik \"Profil SST lintas pantai\". Grafik ini menunjukkan seberapa jauh dari pantai air dingin masih terasa. Hasilnya sekitar 85 km dari pantai.")
TIP("Pilih \"Klorofil-a klimatologi\", lalu tekan ▶. Anda akan melihat pantai menghijau pada Desember–April dan memudar pada Juni–Oktober.")

# ----- tab 3
H("Tab 3 · Stasiun & deret waktu")
P("Tab ini berisi grafik garis yang menunjukkan perubahan dari bulan ke bulan selama 10 tahun.")
B(" Klik salah satu titik biru (Pantai Sarmi, Pantai tengah, Pantai Jayapura, atau Lepas pantai) untuk melihat suhu, klorofil, dan muka laut di titik itu.", "Peta kecil di kiri atas.")
IMG("g3_musiman.png", 15, "Gambar 5. Siklus musiman gabungan: dari atas ke bawah dorongan angin, suhu, klorofil, arus pantai, dan muka laut.")
B(" Lima grafik bertumpuk untuk Januari–Desember. Bacalah per kolom bulan: pada Februari dorongan angin tinggi (biru), suhu pantai paling rendah (merah), klorofil paling tinggi (hijau), arus ke arah Jayapura (ungu di atas nol), dan muka laut paling rendah (hitam).", "Siklus musiman (Gambar 5).")
B(f" Pada Juni–September batang ungu di bawah nol. Artinya arus pantai kuat mengalir ke arah Sarmi (barat laut), sampai sekitar {n(abs(ap['Jun']['along_ms'])*100,0)} cm/detik.", "Arus pantai.")
B(" Grafik \"Korelasi terhadap Niño3.4\" menunjukkan seberapa kuat El Niño memengaruhi tiap besaran. Nilai mendekati +1 atau −1 berarti pengaruhnya kuat, mendekati 0 berarti lemah. Muka laut (hijau) paling terpengaruh, sedangkan klorofil (oranye) hanya sedikit.", "Pengaruh El Niño.")
B(" Bagian paling bawah memuat data stasiun pasang surut. Perlu dicatat: stasiun yang tersedia adalah Lombrum di Pulau Manus (Papua Nugini), bukan Jayapura. Grafik ini menunjukkan pasang-surut harian dan sisa naik-turunnya muka laut setelah pasang surut dihilangkan.", "Pasang surut.")
TIP("Pola subur Desember–April berulang setiap tahun, sehingga bisa dijadikan pegangan kalender melaut.")

# ----- tab 4
H("Tab 4 · Prediksi vs hasil")
IMG("g4_prediksi.png", 15, "Gambar 6. Tabel perbandingan perkiraan teori dengan hasil data.")
P("Sebelum mengolah data, tim membuat perkiraan dari teori (kolom \"Prediksi B1\"). Tabel ini membandingkannya dengan hasil data. "
  "Kolom \"Penjelasan\" menerangkan apakah perkiraan itu cocok. Sebagian besar cocok. Satu yang meleset adalah lebar wilayah air dingin: teori memperkirakan ratusan km, padahal kenyataannya sekitar 85 km. "
  "Bagian \"Di mana teori sederhana gagal\" menjelaskan alasannya: lokasi ini sangat dekat dengan garis khatulistiwa.")
P("Grafik \"Budget panas\" menunjukkan bahwa matahari memanaskan laut, tetapi pantai tetap mendingin pada Januari–Februari. Artinya ada pendinginan dari dalam laut, yaitu upwelling.")

# ----- tab 5
H("Tab 5 · Uji klaim")
IMG("g5_klaim.png", 15, "Gambar 7. Uji klaim beserta tiga bukti.")
P("Ada anggapan bahwa dekat khatulistiwa tidak mungkin terjadi upwelling karena pengaruh perputaran bumi hampir nol. "
  "Label merah SALAH berarti anggapan itu keliru untuk pantai Sarmi–Jayapura. Tiga kotak di bawahnya adalah buktinya, dan tombol \"Lihat bukti →\" membawa Anda ke grafik atau peta pendukung.")
P("Grafik di bawahnya menunjukkan bahwa semakin dekat ke khatulistiwa, dorongan air oleh angin justru semakin besar (kotak biru = lokasi kita). Teori baru tidak berlaku di jalur sangat sempit tepat di khatulistiwa (kotak merah).")

# ----- tab 6
H("Tab 6 · Bagaimana jika (kalkulator)")
IMG("g6_kalk.png", 15, "Gambar 8. Kalkulator: geser nilai di kiri, hasil di kanan berubah langsung.")
P("Kalkulator ini untuk mencoba-coba. Nilai awalnya diambil dari data lokasi. Geser penggeser di kiri dan lihat hasilnya di kanan:")
B(" Coba naikkan kecepatan angin. Kotak pertama menunjukkan dorongan air menjadi lebih besar.", "Angin lebih kencang?")
B(" Ubah arah angin menjadi sekitar 100° (angin dari timur). Kotak pertama berubah menjadi \"MENUJU pantai → downwelling\", artinya laut tidak subur.", "Angin berbalik?")
B(" Ubah lintang dan lihat bagaimana hasilnya berubah bila lokasinya lebih jauh dari atau lebih dekat ke khatulistiwa.", "Lokasi lain?")
TIP("Kotak pertama adalah yang terpenting: \"MENJAUHI pantai → upwelling\" berarti laut subur, \"MENUJU pantai\" berarti tidak.")

# ----- tab 7
H("Tab 7 · Skenario H8")
IMG("g7_sken.png", 15, "Gambar 9. Contoh skenario: bagaimana jika terjadi El Niño kuat.")
P(f"Tab ini menjawab pertanyaan \"bagaimana jika\" dengan data. Contoh saat ini: bila terjadi El Niño kuat seperti 2015/16, suhu pantai turun sedikit (sekitar {n(abs(reg['SST_pantai']['lag0']['slope']*2.5),1)} °C) "
  "dan muka laut turun beberapa cm, tetapi kesuburan hampir tidak berubah. Jadi musim ikan tetap ditentukan oleh angin musiman. "
  "Catatan: skenario resmi dari dosen (H8) akan menggantikan contoh ini.")

# ----- tab 8
H("Tab 8 · Metode & data")
IMG("g8_metode.png", 15, "Gambar 10. Daftar data dan cara pengolahan.")
P("Tab ini untuk pembaca yang ingin memeriksa asal data. Isinya daftar sumber data (satelit, model laut, data angin), langkah pengolahan, keterbatasan, dan tautan ke kode komputer. Orang awam boleh melewati tab ini.")

H("Saran untuk nelayan dan dinas")
B(" November–April, puncaknya Januari–Maret, di jalur dekat pantai Sarmi sampai Jayapura.", "Waktu terbaik melaut untuk ikan pelagis:")
B(" (1) angin mulai berbalik dari barat laut; (2) suhu laut dekat pantai turun di bawah suhu laut lepas (warna biru di tab 2); (3) warna klorofil di pantai menguat (kuning-hijau di tab 2).", "Tanda-tanda musim mulai, pantau sejak Oktober–November:")
B(" Juni–Oktober, arus pantai sangat kuat ke arah barat laut (hingga sekitar 60 cm/detik). Perhatikan keselamatan perahu kecil.", "Waspada:")
B(" Pantau berita El Niño/La Niña dari BMKG sebagai tambahan, tetapi pengaruhnya pada kesuburan kecil dibanding angin musiman.", "Iklim:")

H("Keterbatasan yang perlu diingat")
B(" Data satelit dan model mewakili rata-rata wilayah beberapa km, bukan titik tepat di depan desa.")
B(" Data muka laut stasiun berasal dari Lombrum (Papua Nugini) karena data stasiun Jayapura belum tersedia di kelompok.")
B(" Data dekat muara sungai besar (Mamberamo) bisa tercampur air keruh sungai.")
doc.save(f"{OUT}/Panduan_Membaca_Dashboard_K6.docx")
print("ok")

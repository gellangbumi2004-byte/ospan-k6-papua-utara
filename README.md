# OSPAN Kelompok 6 · Pantai utara Papua: upwelling dekat ekuator?

**Dashboard:** https://gellangbumi2004-byte.github.io/ospan-k6-papua-utara/

Kasus: pantai Sarmi–Jayapura (138–141° BT, 0–3° LS), Januari 2015 – Desember 2024.
Klaim yang diuji: *"Dekat ekuator tidak mungkin terjadi upwelling Ekman karena Coriolis hampir nol."* → **SALAH**.

## Anggota dan pembagian kerja

| No. | Nama | NIM | Tugas |
|---|---|---|---|
| 1 | Raditya Ramadhan | 12923009 | Unduh dan kendali mutu semua data; pasut Lombrum (D1); batimetri GEBCO (D8) dan garis pantai |
| 2 | Yusuf Ahmad Rayhan | 12924018 | Angin ERA5 (D7): transpor Ekman, Ekman pumping, budget panas; prediksi B1; tab 6 |
| 3 | Manuel Partogi Siagian | 12924037 | SST OSTIA (D4) dan klorofil (D5); lebar zona dingin; tab 2 Peta |
| 4 | Gellang Shaka Bumi | 12924047 | GLORYS (D6): arus pantai, MLD, D20, N², R; integrasi dashboard dan GitHub; ringkasan teknis |
| 5 | Keenandyo Adelghassan Xavier | 12924053 | Muka laut DUACS (D3) dan Niño3.4 (D10): regresi, lag-korelasi; tab 5 Uji klaim; tab 7 Skenario |

## Hasil utama

- Upwelling pantai terjadi November–April, terkuat Desember–Maret dan puncaknya Februari, didorong angin monsun barat laut. Transpor Ekman DJF +6,0 m²/s menjauhi pantai.
- Pada Februari SST pantai 0,59 °C lebih dingin dari laut lepas, dan klorofil pantai 4,5× nilai Agustus.
- Arus pantai berbalik: ke tenggara pada DJF (+17 cm/s), ke barat laut pada JJA (−62 cm/s, NGCC).
- Lebar zona dingin hanya 85 km, jauh lebih kecil dari radius deformasi R = 380 km. Teori bidang-f gagal karena lokasi terlalu dekat ekuator.
- ENSO terutama mengubah muka laut (−6,6 cm/°C) dan termoklin (−11,6 m/°C), tetapi pengaruhnya kecil pada SST dan klorofil pantai.

## Dokumen (`laporan/`)

| Berkas | Isi |
|---|---|
| [Ringkasan_Teknis_K6_Papua_Utara.pdf](laporan/Ringkasan_Teknis_K6_Papua_Utara.pdf) | Ringkasan teknis ≤ 5 halaman: prediksi B1, rumus, masukan bersumber, empat hitungan B3, keterbatasan, pustaka |
| [Panduan_Membaca_Dashboard_K6.pdf](laporan/Panduan_Membaca_Dashboard_K6.pdf) | Panduan membaca dashboard untuk orang awam |
| [Penjelasan_Angka_Peta_Grafik_Dashboard_K6.pdf](laporan/Penjelasan_Angka_Peta_Grafik_Dashboard_K6.pdf) | Penjelasan setiap angka, peta, dan grafik: asal data dan cara hitung |

## Isi repositori

```
docs/          dashboard statis (GitHub Pages dari main /docs)
  index.html, app.js, style.css
  data/        dashboard.json, prediksi_b1.json (terkunci), coast.geojson, img/ (lapisan peta)
  lib/         Leaflet 1.9.4 dan Plotly 2.35.2 (lokal, tanpa CDN)
scripts/       kode pengolahan dan pembuat dokumen
data_turunan/  hasil olahan (CSV/JSON) yang dibaca dashboard dan laporan
laporan/       PDF di atas
```

## Data

| Kode | Dataset | Produk |
|---|---|---|
| D1 | Pasut jam-an UHSLC #400 Lombrum (PNG); Jayapura tidak ada di data | UHSLC Fast Delivery |
| D3 | Anomali muka laut 0,125° harian | CMEMS SEALEVEL_GLO_PHY_L4_MY_008_047 (DUACS) |
| D4 | SST 0,05° harian | CMEMS SST_GLO_SST_L4_REP_OBSERVATIONS_010_011 (OSTIA) |
| D5 | Klorofil-a 4 km bulanan | CMEMS OCEANCOLOUR_GLO_BGC_L4_MY_009_104 |
| D6 | Arus, suhu, salinitas, MLD 1/12° bulanan, 0–541 m | CMEMS GLOBAL_MULTIYEAR_PHY_001_030 (GLORYS12V1) |
| D7 | Angin 10 m dan fluks panas 0,25° | ECMWF ERA5 single levels |
| D8 | Batimetri | GEBCO_2026 |
| D10 | Indeks Niño3.4 bulanan | NOAA PSL (HadISST) |

Data mentah tidak disimpan di repositori karena ukurannya besar. ID produk, domain, dan periode di atas (dan di tab 8 dashboard) cukup untuk mengunduh ulang.

## Menjalankan ulang

```
pip install -r requirements.txt
playwright install chromium   # hanya untuk langkah 6 dan 9
```

1. Siapkan data mentah:
   - `RAW_BESAR/`: OSTIA SST, GLORYS12 P1M, DUACS SLA P1D, ERA5 `2015-2019.grib` dan `2020-2024.grib`
   - `RAW_KECIL/`: `h400.nc`, `d400.nc`, `chl_cmems_P1M.nc`, `nino34.long.anom.csv`, `gebco/gebco_2026_n0.0_s-3.0_w138.0_e141.0.nc`
   - `OUT/` berisi subfolder kosong `data_turunan/` dan `figs/`
2. `python scripts/s1_small.py RAW_KECIL OUT`: pasut, klorofil, Niño3.4, GEBCO
3. `python scripts/s2_main.py RAW_BESAR RAW_KECIL OUT`: Ekman, R, arus pantai, regresi, budget panas → `hasil_lengkap.json`
4. `python scripts/s4_dashboard_data.py RAW_BESAR RAW_KECIL OUT docs`: berkas `docs/data/` untuk dashboard
5. `python scripts/s3_laporan.py OUT`: ringkasan teknis (.docx)
6. `python scripts/s7_screenshot_dashboard.py docs SHOTS`: screenshot tab dashboard
7. `python scripts/s5_panduan.py OUT SHOTS`: panduan awam (.docx)
8. `python scripts/s6_penjelasan.py docs/data SHOTS OUT/penjelasan.docx`: penjelasan angka, peta, grafik (.docx)
9. `python scripts/s8_uji_dashboard.py docs`: uji semua tab (cek NaN, undefined, error konsol)

Berkas .docx diubah ke PDF dengan LibreOffice: `soffice --headless --convert-to pdf FILE.docx`.
Untuk melihat dashboard secara lokal: `python -m http.server --directory docs`, lalu buka http://localhost:8000.

Prediksi B1 di `docs/data/prediksi_b1.json` dibuat sebelum data diolah dan tidak diubah sesudahnya.

## Catatan

- Skenario di tab 7 masih contoh (El Niño kuat). Akan diganti setelah skenario H8 resmi diberikan dosen.
- Peta dasar memakai ubin Esri World Ocean Base, jadi butuh internet. Lapisan data tetap tampil tanpa peta dasar.

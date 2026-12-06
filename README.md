# OSPAN Kelompok 6 · Pantai utara Papua: upwelling dekat ekuator?

Dashboard: folder `docs/` (aktifkan GitHub Pages dari branch `main`, folder `/docs`).

## Alur
1. Unduh data mentah (lihat tab 8 dashboard untuk ID produk, domain, periode) ke dua folder:
   - `RAW_BESAR/`: OSTIA SST, GLORYS12 P1M, DUACS SLA P1D, ERA5 `2015-2019.grib`, `2020-2024.grib`
   - `RAW_KECIL/`: `h400.nc`, `d400.nc`, `chl_cmems_P1M.nc`, `nino34.long.anom.csv`, `gebco/gebco_2026_n0.0_s-3.0_w138.0_e141.0.nc`
2. `python scripts/s1_small.py RAW_KECIL OUT` (pasut, klorofil, Niño3.4, GEBCO)
3. `python scripts/s2_main.py RAW_BESAR RAW_KECIL OUT` (Ekman, R, arus pantai, regresi, budget panas)
4. `python scripts/s3_laporan.py OUT` (ringkasan teknis .docx)
5. `python scripts/s5_panduan.py OUT FOLDER_SCREENSHOT` (panduan membaca dashboard untuk awam; PDF di `laporan/Panduan_Membaca_Dashboard_K6.pdf`)
6. `python scripts/s6_penjelasan.py docs/data FOLDER_SCREENSHOT OUT.docx` (penjelasan setiap angka, peta, grafik: asal data dan cara hitung; PDF di `laporan/Penjelasan_Angka_Peta_Grafik_Dashboard_K6.pdf`)
5. `python scripts/s4_dashboard_data.py RAW_BESAR RAW_KECIL OUT docs` (berkas `docs/data/` untuk dashboard)

`OUT` harus berisi subfolder `data_turunan/` dan `figs/`. Prediksi B1 terkunci ada di `docs/data/prediksi_b1.json`.
Data turunan hasil run ada di `data_turunan/`.

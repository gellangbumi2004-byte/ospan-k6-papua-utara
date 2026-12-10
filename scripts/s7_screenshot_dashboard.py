"""Ambil screenshot tab dashboard untuk panduan/penjelasan. Pemakaian: python s7_screenshot_dashboard.py docs FOLDER_SCREENSHOT"""
import sys, subprocess, time
from playwright.sync_api import sync_playwright
root, out = sys.argv[1], sys.argv[2]
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8766", "--directory", root], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1300, "height": 820}, device_scale_factor=1.5)
        pg.goto("http://localhost:8766/"); pg.wait_for_timeout(2500)
        pg.screenshot(path=f"{out}/g1_ringkasan.png")
        def tab(t): pg.click(f"nav button[data-tab={t}]"); pg.wait_for_timeout(2500)
        tab("peta"); pg.select_option("#layer", "sst_anom"); pg.fill("#tslider", "1"); pg.dispatch_event("#tslider", "input"); pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{out}/g2_peta_feb.png", clip={"x": 0, "y": 140, "width": 1300, "height": 640})
        pg.fill("#tslider", "7"); pg.dispatch_event("#tslider", "input"); pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{out}/g2_peta_agu.png", clip={"x": 0, "y": 140, "width": 1300, "height": 640})
        pg.select_option("#layer", "chl_clim"); pg.fill("#tslider", "1"); pg.dispatch_event("#tslider", "input")
        pg.uncheck("#showwind"); pg.check("#showcur"); pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{out}/g2_peta_chl.png", clip={"x": 0, "y": 140, "width": 1300, "height": 640})
        tab("stasiun")
        el = pg.locator("#seasonal"); el.scroll_into_view_if_needed(); pg.wait_for_timeout(800); el.screenshot(path=f"{out}/g3_musiman.png")
        el = pg.locator("#coastts"); el.screenshot(path=f"{out}/g3_deret.png")
        el = pg.locator("#lagcorr"); el.screenshot(path=f"{out}/g3_lag.png")
        el = pg.locator("#st-hourly"); el.screenshot(path=f"{out}/g3_pasut.png")
        tab("prediksi"); pg.locator("#predtable").screenshot(path=f"{out}/g4_prediksi.png")
        tab("klaim"); pg.screenshot(path=f"{out}/g5_klaim.png")
        tab("kalkulator"); pg.screenshot(path=f"{out}/g6_kalk.png")
        tab("skenario"); pg.screenshot(path=f"{out}/g7_sken.png")
        tab("metode"); pg.screenshot(path=f"{out}/g8_metode.png")
        b.close()
finally:
    srv.terminate()
print("ok")

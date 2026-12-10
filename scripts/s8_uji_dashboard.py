"""Uji dashboard: buka setiap tab di Chromium, cek NaN/undefined dan error konsol. Pemakaian: python s8_uji_dashboard.py docs"""
import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8767", "--directory", sys.argv[1] if len(sys.argv) > 1 else "docs"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5); errs = []; bad = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1300, "height": 820})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
        pg.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 400 and "localhost" in r.url else None)
        pg.goto("http://localhost:8767/"); pg.wait_for_timeout(2500)
        for t in ["ringkasan","peta","stasiun","prediksi","klaim","kalkulator","skenario","metode"]:
            pg.click(f"nav button[data-tab={t}]"); pg.wait_for_timeout(1500)
            txt = pg.locator(f"#{t}").inner_text()
            print(t, len(txt), "NaN" in txt, "undefined" in txt, pg.locator(f"#{t} .js-plotly-plot").count())
        for k in pg.eval_on_selector_all("#layer option", "o=>o.map(x=>x.value)"):
            pg.click("nav button[data-tab=peta]"); pg.select_option("#layer", k); pg.wait_for_timeout(300)
        pg.click("nav button[data-tab=kalkulator]"); pg.fill("#n_lat", "0.3"); pg.dispatch_event("#n_lat", "input"); pg.wait_for_timeout(300)
        print("calc", pg.locator("#calc-out").inner_text()[:120].replace("\n"," | "))
        pg.click("nav button[data-tab=metode]"); print(pg.locator("#met table").last.inner_text())
        b.close()
finally: srv.terminate()
print("errors", errs); print("bad", bad)

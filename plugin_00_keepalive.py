# ===== UXLAB QOLMASLIK: har 3 daqiqada tashqi manzil orqali o'ziga murojaat (natijasi logda) =====
def keepalive_loop():
    url = os.environ.get("RENDER_EXTERNAL_URL") or "https://kanalga-musiqa-tashovchi.onrender.com"
    n = 0
    while True:
        time.sleep(180)
        n += 1
        try:
            with urllib.request.urlopen(url + "/?k=" + str(n), timeout=25) as res:
                code = res.status
            if n % 5 == 1:
                log.info("Keepalive OK (%s) #%s", code, n)
        except Exception as e:
            log.warning("Keepalive xato: %s", type(e).__name__)


threading.Thread(target=keepalive_loop, daemon=True).start()

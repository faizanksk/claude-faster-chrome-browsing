"""Run every fast-chrome snippet in Chromium against a local test page and check the result.
Needs: pip install playwright && playwright install chromium. Set USE_CHROME=1 to use your installed Chrome."""
import asyncio, json, http.server, threading, functools, os
from playwright.async_api import async_playwright

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/api/items"):
            body = json.dumps({"items": [{"id": i, "name": f"Item {i}", "status": "ok", "secret": "x"} for i in range(3)]}).encode()
            self.send_response(200); self.send_header("content-type", "application/json"); self.end_headers(); self.wfile.write(body); return
        if self.path.startswith("/spreadsheets/d/ABC/gviz"):
            self.send_response(200); self.end_headers(); self.wfile.write(b'"a","b"\n"1","2"\n'); return
        if self.path.startswith("/document/d/DOC/export"):
            self.send_response(200); self.end_headers(); self.wfile.write(b"Doc body text"); return
        return super().do_GET()

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8799), functools.partial(H, directory=os.path.dirname(os.path.abspath(__file__))))
threading.Thread(target=srv.serve_forever, daemon=True).start()
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "fast-chrome", "references", "snippets.json")))

CHECKS = [
    ("wait_for", None, lambda r: r["found"] and r["text"] == "Loaded late"),
    ("page_settled", None, lambda r: r["settled"]),
    ("table_csv", None, lambda r: r.splitlines()[1] == '1001,Paid,"Gift, wrap ""red"""'),
    ("links", '"docs"', lambda r: len(r) == 2),
    ("main_text", None, lambda r: "Orders dashboard" in r),
    ("find_data_feeds", None, lambda r: any("/api/items" in u for u in r)),
    ("fetch_json", None, lambda r: r["total"] == 3 and "secret" not in r["rows"][0]),
    ("google_files", '[["ABC","Sheet 1"]], ["DOC"]', lambda r: r["sheet:ABC:Sheet 1"].startswith('"a"') and r["doc:DOC"] == "Doc body text"),
    ("scroll_collect", None, lambda r: r["count"] == 500),
    ("deep_query", None, lambda r: "Shadow button" in r),
    ("frame_text", None, lambda r: "Inside the frame" in r[0]["text"]),
    ("dialog_guard", None, lambda r: "guard on" in r),
    ("set_input", None, lambda r: r["value"] == "Test value"),
    ("click_text", None, lambda r: r.startswith("clicked")),
    ("page_check", None, lambda r: r["h1"] == "Orders dashboard" and r["loginish"] is False),
]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome" if os.environ.get("USE_CHROME") else None)
        pg = await b.new_page()
        await pg.goto("http://127.0.0.1:8799/test-page.html")
        ok = 0
        for name, args, check in CHECKS:
            code = S[name] if args is None else S[name][: S[name].rfind("})()")] + "})(" + args + ")"
            try:
                r = await pg.evaluate("async () => " + code.replace("await ", "", 1))
                passed = bool(check(r))
            except Exception as e:
                r, passed = str(e)[:200], False
            ok += passed
            print(("PASS " if passed else "FAIL ") + name, "" if passed else json.dumps(r)[:300])
        # dialog guard really prevents the destructive confirm
        await pg.click("text=Delete")
        deleted = await pg.evaluate("document.body.dataset.deleted || 'no'")
        print("PASS dialog_guard blocks confirm" if deleted == "no" else "FAIL dialog_guard", deleted)
        print(f"{ok}/{len(CHECKS)} snippets passed"); await b.close()
asyncio.run(main())

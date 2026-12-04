# Fast Chrome snippets

Paste a snippet as the `text` of one `javascript_tool` call (action `javascript_exec`). Each one is an async function called on the spot, so the tool returns its result. To change arguments, edit the defaults in the first line or pass values in the final `()`. All of them are read only except `set_input`, `click_text` and `dialog_guard`.

Tested in Chrome against `tests/test-page.html` (15 of 15 passing, 3 Dec 2026). Run `python3 tests/test_snippets.py` to check them yourself.

## page_check: Where am I?
URL, title, first heading, ready state and a sign in hint. Put it at the end of every navigation batch.
Arguments: none

```js
await (async () => { return { url: location.href, title: document.title, h1: document.querySelector("h1")?.innerText.trim().slice(0, 120) || null, ready: document.readyState, loginish: /sign in|log in|password/i.test(document.body.innerText.slice(0, 3000)) }; })()
```

## page_settled: Wait until the page is quiet
Waits until the document is complete and no new resources load for quietMs. Use after navigating to dynamic apps.
Arguments: quietMs = 600, maxMs = 10000

```js
await (async (quietMs = 600, maxMs = 10000) => { const t0 = Date.now(); let n = performance.getEntriesByType("resource").length, last = Date.now(); while (Date.now() - t0 < maxMs) { await new Promise(r => setTimeout(r, 150)); const m = performance.getEntriesByType("resource").length; if (m !== n) { n = m; last = Date.now(); } if (document.readyState === "complete" && Date.now() - last >= quietMs) return { settled: true, ms: Date.now() - t0, resources: n }; } return { settled: false, ms: maxMs, resources: n }; })()
```

## wait_for: Wait for one element
Polls for a visible element instead of a fixed sleep.
Arguments: sel, ms

```js
await (async (sel = "#late", ms = 8000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const el = document.querySelector(sel); if (el && el.offsetParent !== null) return { found: true, waited_ms: Date.now() - t0, text: el.innerText.slice(0, 200) }; await new Promise(r => setTimeout(r, 150)); } return { found: false, waited_ms: ms }; })()
```

## main_text: Main content text
Text of main, article or role=main (falls back to body), blank lines squeezed, capped.
Arguments: max = 6000

```js
await (async (max = 6000) => { const root = document.querySelector("main, article, [role=main]") || document.body; return root.innerText.replace(/\n{3,}/g, "\n\n").slice(0, max); })()
```

## table_csv: Table as CSV
Any HTML table as clean CSV with proper quoting, capped rows.
Arguments: sel = "table", maxRows = 200

```js
await (async (sel = "table", maxRows = 200) => { const t = document.querySelector(sel); if (!t) return "no table"; const q = s => /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; const rows = [...t.querySelectorAll("tr")].slice(0, maxRows + 1).map(r => [...r.querySelectorAll("th,td")].map(c => q(c.innerText.trim().replace(/\s+/g, " "))).join(",")); return rows.join("\n"); })()
```

## links: Links
Unique links with their text, optional filter on URL or text.
Arguments: filter = "", max = 100

```js
await (async (filter = "", max = 100) => { const m = new Map([...document.querySelectorAll("a[href]")].map(a => [a.href, a.innerText.trim().slice(0, 80)])); return [...m.entries()].filter(([h, t]) => !filter || h.includes(filter) || t.toLowerCase().includes(filter.toLowerCase())).slice(0, max).map(([href, text]) => ({ text, href })); })()
```

## find_data_feeds: Find the page's data feeds
Lists fetch and XHR URLs the page has called. Same goal as read_network_requests, from inside the page.
Arguments: filter = ""

```js
await (async (filter = "") => { const urls = performance.getEntriesByType("resource").filter(e => ["fetch", "xmlhttprequest"].includes(e.initiatorType)).map(e => e.name).filter(u => !filter || u.includes(filter)); return [...new Set(urls)].slice(0, 40); })()
```

## fetch_json: Call a data feed
GET a same origin JSON endpoint with the user's session and keep only the fields you need. Handles items, data and results wrappers.
Arguments: url, pick = [fields]

```js
await (async (url = "/api/items?page=1", pick = ["id", "name", "status"]) => { const r = await fetch(url, { credentials: "include", headers: { accept: "application/json" } }); if (!r.ok) return { status: r.status }; const j = await r.json(); const arr = Array.isArray(j) ? j : (j.items || j.data || j.results || []); return { status: r.status, total: arr.length, rows: arr.slice(0, 50).map(o => Object.fromEntries(pick.map(k => [k, o[k]]))) }; })()
```

## google_files: Google Sheets and Docs in one call
Run from any docs.google.com tab. Sheets as CSV and Docs as text, several at once.
Arguments: sheets = [[id, tab], ...], docs = [id, ...]

```js
await (async (sheets = [], docs = []) => { const one = async (u) => { const r = await fetch(u, { credentials: "include" }); return r.ok ? (await r.text()).slice(0, 20000) : "HTTP " + r.status; }; const out = {}; await Promise.all([...sheets.map(async ([id, tab]) => { out["sheet:" + id + ":" + tab] = await one(`/spreadsheets/d/${id}/gviz/tq?tqx=out:csv&sheet=${encodeURIComponent(tab)}`); }), ...docs.map(async id => { out["doc:" + id] = await one(`/document/d/${id}/export?format=txt`); })]); return out; })()
```

## scroll_collect: Virtual lists and infinite scroll
Scrolls a container and keeps unique rows (by data-id or text) until three scrolls add nothing.
Arguments: scroller, item, maxSteps = 60

```js
await (async (scroller = "#list", item = ".row", maxSteps = 60) => { const box = document.querySelector(scroller) || document.scrollingElement; const seen = new Map(); let still = 0; for (let i = 0; i < maxSteps && still < 3; i++) { const before = seen.size; box.querySelectorAll(item).forEach(el => seen.set(el.dataset.id || el.innerText.trim(), el.innerText.trim().slice(0, 120))); box.scrollTop += box.clientHeight * 0.9; await new Promise(r => setTimeout(r, 200)); still = seen.size === before ? still + 1 : 0; } return { count: seen.size, items: [...seen.values()].slice(0, 300) }; })()
```

## deep_query: Shadow DOM
Finds elements inside shadow roots and returns their labels.
Arguments: sel = "button", max = 20

```js
await (async (sel = "button", max = 20) => { const out = []; const walk = (root) => { root.querySelectorAll(sel).forEach(e => out.length < max && out.push((e.innerText || e.value || e.getAttribute("aria-label") || "").trim().slice(0, 80))); root.querySelectorAll("*").forEach(e => e.shadowRoot && walk(e.shadowRoot)); }; walk(document); return out; })()
```

## frame_text: Iframes
Text of same origin iframes; reports cross origin frames so you can navigate to their src.
Arguments: max = 3000

```js
await (async (max = 3000) => { return [...document.querySelectorAll("iframe")].map((f, i) => { try { return { i, src: f.src, text: f.contentDocument.body.innerText.slice(0, max) }; } catch (e) { return { i, src: f.src, text: "cross origin: navigate the tab to src instead" }; } }); })()
```

## dialog_guard: Dialog guard
Stops native dialogs from freezing the session: alerts are logged, confirm answers Cancel, prompt answers null. Read window.__dialogs to see what was asked. Reload to remove.
Arguments: none

```js
await (async () => { window.__dialogs = []; window.alert = m => window.__dialogs.push(["alert", String(m)]); window.confirm = m => (window.__dialogs.push(["confirm", String(m)]), false); window.prompt = m => (window.__dialogs.push(["prompt", String(m)]), null); return "dialog guard on: alerts logged, confirm answers Cancel, prompt answers null"; })()
```

## set_input: Framework safe input
Sets an input or textarea the way React and similar frameworks expect (native setter plus input and change events). Use when form_input does not stick.
Arguments: sel, value

```js
await (async (sel = "#name", value = "Test value") => { const el = document.querySelector(sel); if (!el) return "not found"; const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype; Object.getOwnPropertyDescriptor(proto, "value").set.call(el, value); el.dispatchEvent(new Event("input", { bubbles: true })); el.dispatchEvent(new Event("change", { bubbles: true })); return { value: el.value }; })()
```

## click_text: Click by label
Clicks the first button, link or role=button whose text matches (exact first, then contains).
Arguments: text, tag

```js
await (async (text = "Load more", tag = "button, a, [role=button]") => { const el = [...document.querySelectorAll(tag)].find(e => e.innerText.trim().toLowerCase() === text.toLowerCase()) || [...document.querySelectorAll(tag)].find(e => e.innerText.toLowerCase().includes(text.toLowerCase())); if (!el) return "not found"; el.scrollIntoView({ block: "center" }); el.click(); return "clicked: " + el.innerText.trim().slice(0, 60); })()
```

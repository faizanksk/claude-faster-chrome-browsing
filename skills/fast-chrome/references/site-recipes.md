# Site recipes

Record the fastest verified route for each site you use often. One row per task. Keep URLs as patterns with placeholders, never real IDs, tokens or customer data.

| Site | Task | Fastest route (deep link, data feed or snippet) | Verified on |
|---|---|---|---|
| Google Sheets | Read one tab | From any docs.google.com tab: `google_files` with `/spreadsheets/d/<ID>/gviz/tq?tqx=out:csv&sheet=<Tab>` | |
| Google Docs | Read a doc | From any docs.google.com tab: `google_files` with `/document/d/<ID>/export?format=txt` | |
| Example dashboard | Read the orders list | `read_network_requests` with `urlPattern: "/api/orders"`, then `fetch_json` with `?page=1&limit=100` | |

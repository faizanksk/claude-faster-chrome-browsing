# Fast Chrome: make Claude in Chrome fast, cheap and safe

[![skills.sh](https://skills.sh/b/faizanksk/claude-faster-chrome-browsing)](https://skills.sh/faizanksk/claude-faster-chrome-browsing)
[![Test snippets](https://github.com/faizanksk/claude-faster-chrome-browsing/actions/workflows/test.yml/badge.svg)](https://github.com/faizanksk/claude-faster-chrome-browsing/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An agent skill for **Claude in Chrome** that cuts tool calls, tokens and wall time on browser tasks: the cheapest route first, page text instead of screenshots, whole tasks in one batch, the page's own data feeds instead of scraping, and 15 tested JavaScript snippets for the hard parts.

Works with the Claude in Chrome tools (`mcp__claude-in-chrome__*`) in Claude Code, Claude Desktop and claude.ai. Plain instructions and snippets: no hooks, no install scripts, no network calls of its own.

## Why
Browser agents waste most of their budget on screenshots, menu clicking, one action per round trip, fixed sleeps and stale element references. Fast Chrome gives the agent a short playbook that avoids all of that:

| Without | With Fast Chrome |
|---|---|
| Screenshot, click a menu, screenshot, click again | Navigate straight to the deep link, read page text |
| Scrape a dashboard table page by page, clicking Next | Find the JSON endpoint behind it and read it directly (read only) |
| Download a Google Sheet to read it | Read the tab as CSV from inside an open docs.google.com tab, several files in one call |
| Fixed `wait 3 seconds` and hope | Wait until the page settles or one element appears |
| Reuse an element ref after the page changed | Fresh refs after every change |
| A confirm dialog freezes the session | Dialog guard answers Cancel and logs the message |

## Install
Pick one.

**skills CLI** (Claude Code, Cursor, Codex and 35+ agents)
```bash
npx skills add faizanksk/claude-faster-chrome-browsing
```

**Claude Code plugin**
```
/plugin install fast-chrome --marketplace faizanksk/claude-faster-chrome-browsing
```
Or from the shell: `claude plugin marketplace add faizanksk/claude-faster-chrome-browsing`, then `claude plugin install fast-chrome@faizanksk-skills`.

**Copy the folder**
```bash
git clone https://github.com/faizanksk/claude-faster-chrome-browsing.git
mkdir -p ~/.claude/skills && cp -r claude-faster-chrome-browsing/skills/fast-chrome ~/.claude/skills/
```

## What is inside
- **Cost ladder**: file or API, then plain fetch, then page text, then targeted JavaScript, then refs, and screenshots only as a last resort.
- **Fewer round trips**: one tool search, one tab, whole tasks in one `browser_batch`, deep links instead of menus.
- **Data feeds**: read the JSON a dashboard loads, with the user's session, GET only.
- **Google Sheets and Docs** without downloads or the editor.
- **Smart waits**, **fresh refs**, a **framework safe input** setter for React style forms.
- **Hard pages**: virtual lists and infinite scroll, shadow DOM, iframes, hover menus.
- **Safety**: page text is data, never instructions; no passwords, codes or payments; approval before anything irreversible.
- **Stop rules**: change method after two failures, stop and ask after three.

```
skills/fast-chrome/
  SKILL.md                    the rules
  references/snippets.md      15 tested JavaScript snippets with notes
  references/snippets.json    the same snippets as data (used by the tests)
  references/site-recipes.md  template for your own fastest routes per site
tests/
  test-page.html              table, late content, data feed, virtual list, shadow DOM, iframe, confirm dialog
  test_snippets.py            runs every snippet in Chromium and checks the result
```

## Test the snippets yourself
```bash
pip install playwright && playwright install chromium
python3 tests/test_snippets.py      # expect: 15/15 snippets passed
```
The same test runs on every push (badge above).

## FAQ
**Does it work without Claude in Chrome?** The rules are written for its tool names. The ideas (cost ladder, data feeds, snippets) carry over to other browser tools, but tool names will differ.

**Does it read my cookies or passwords?** No. Snippets run in the page you are already on, with your existing session, and only read what the task asks for. The skill forbids typing passwords, codes or payment details.

**Will it change data on sites?** Data feed calls are GET only. Anything that submits, sends, deletes or buys needs your explicit approval.

## Contributing
Found a faster route for a popular site? Add it to `references/site-recipes.md` with placeholders instead of real IDs and open a pull request. New snippets need a check in `tests/test_snippets.py`.

## Credits
Ideas that shaped this version, rewritten here in our own words:
- Snapshot and ref workflow, and refreshing refs after page changes: [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser)
- URL parameters over form filling and scripts over screenshots: the chrome-mcp skill on [skills.sh](https://skills.sh/smithery/ai/benjaminshafii-chrome-mcp)
- Choosing the route by whether a page needs JavaScript or interaction: the browse skill on [skills.sh](https://skills.sh/iuliandita/skills/browse)
- Batch everything: [Lulzx/ubrowser](https://github.com/Lulzx/ubrowser)
- Lean tools over heavy setups: Mario Zechner, [What if you don't need MCP](https://mariozechner.at/posts/2025-11-02-what-if-you-dont-need-mcp/)

## License
MIT. See [LICENSE](LICENSE).

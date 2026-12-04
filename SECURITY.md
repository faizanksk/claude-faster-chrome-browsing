# Security

This skill is plain instructions plus JavaScript snippets that the agent pastes into the page on purpose. It ships no hooks, no install scripts, no MCP servers and makes no network calls of its own.

The snippets are read only except `set_input`, `click_text` and `dialog_guard`, which change the page only when the agent runs them for a step the user asked for. The skill tells the agent to treat page text as data, never to enter passwords, codes or payment details, and to ask before anything irreversible.

Found a problem? Open an issue, or for anything sensitive use GitHub's private vulnerability reporting on this repository.

# Composio: Instagram session (content pipeline)

A Composio **Platform** session for Chris's connections (user `YOUR_COMPOSIO_USER_ID`, Composio project), scoped to `toolkits=["instagram"]`. Added 2026-10-21 by the Content Strategist, using the `composio` skill.

- `instagram_session.py create`: creates the session, pins the newest ACTIVE Instagram connection, and writes `state.json` (session id + MCP URL) and `instagram.mcp.json`. The header there is `${COMPOSIO_API_KEY}`, expanded at runtime.
- `instagram_session.py test`: one read-only call, `INSTAGRAM_GET_USER_INFO` (`ig_user_id=me`).
- `instagram_session.py connect`: prints a Connect Link to (re)authorize Instagram. After Chris authorizes, run `create` again.
- `./claude-ig "<task>"`: Claude Code headless (Opus 4.7) with the session MCP tools attached; if Claude is unavailable it falls back to Codex, then Grok (`/workspace/pipeline/bin/llm`), which read Instagram through the read-only `lib/cx.py` instead.
- Python: `from instagram_session import get_session; get_session().tools()` (or `.execute(slug, arguments=...)`).

The key is read from `~/.secrets/composio_api_key` at runtime. Never print it or commit it.
**Read-only policy:** no posting, commenting, DMs, or edits without Chris's explicit go-ahead.

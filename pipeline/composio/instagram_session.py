#!/usr/bin/env python3
"""Composio session for Chris's Instagram, scoped to the "instagram" toolkit only.

Usage (run with ./.venv/bin/python, or via ./claude-ig for the agent):
  instagram_session.py create    # new IG-only session; writes state.json + instagram.mcp.json
  instagram_session.py test      # one read-only call: INSTAGRAM_GET_USER_INFO (ig_user_id=me)
  instagram_session.py connect   # print a Composio Connect Link to (re)authorize Instagram

Python agents: `from instagram_session import get_session; tools = get_session().tools()`.
Agent: ./claude-ig "<task>"  (Opus 4.7 with this session MCP server; falls back to Codex/Grok via /workspace/pipeline/bin/llm).

The project key is read at runtime from ~/.secrets/composio_api_key (or $COMPOSIO_API_KEY).
It is never printed and never written to disk here; instagram.mcp.json uses ${COMPOSIO_API_KEY}.
Read-only by policy: Chris must explicitly approve any post, comment, DM, or edit.
"""
import json, os, sys, pathlib, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
STATE = HERE / "state.json"            # session id + MCP URL (not secrets)
MCP_CONFIG = HERE / "instagram.mcp.json"
USER_ID = os.environ.get("COMPOSIO_USER_ID", "YOUR_COMPOSIO_USER_ID")   # Composio project user that owns Chris's connections
TOOLKITS = ["instagram"]
API = "https://backend.composio.dev/api/v3"


def _load_key():
    if not os.environ.get("COMPOSIO_API_KEY"):
        os.environ["COMPOSIO_API_KEY"] = pathlib.Path("~/.secrets/composio_api_key").expanduser().read_text().strip()


def _newest_active_instagram_account():
    """Pin the newest ACTIVE Instagram connection (an old EXPIRED one also exists)."""
    req = urllib.request.Request(
        f"{API}/connected_accounts?toolkit_slugs=instagram&user_ids={USER_ID}&limit=50",
        headers={"x-api-key": os.environ["COMPOSIO_API_KEY"]})
    items = json.load(urllib.request.urlopen(req, timeout=60)).get("items", [])
    active = [i for i in items if i.get("status") == "ACTIVE" and i.get("user_id") == USER_ID]
    active.sort(key=lambda i: i.get("updated_at") or i.get("created_at") or "", reverse=True)
    return active[0]["id"] if active else None


def _client():
    _load_key()
    from composio import Composio
    return Composio()


def create_session():
    c = _client()
    kwargs = dict(user_id=USER_ID, toolkits=TOOLKITS, mcp=True)
    ca = _newest_active_instagram_account()
    if ca:
        kwargs["connected_accounts"] = {"instagram": ca}
    s = c.sessions.create(**kwargs)
    STATE.write_text(json.dumps({"session_id": s.session_id, "user_id": USER_ID, "toolkits": TOOLKITS,
                                 "connected_account": ca, "mcp_url": s.mcp.url}, indent=2) + "\n")
    MCP_CONFIG.write_text(json.dumps({"mcpServers": {"composio-instagram": {
        "type": "http", "url": s.mcp.url,
        "headers": {"x-api-key": "${COMPOSIO_API_KEY}"}}}}, indent=2) + "\n")
    return s


def get_session():
    """Resume the saved session (create one if none). Use .tools() / .execute() on it."""
    if not STATE.exists():
        return create_session()
    c = _client()
    return c.sessions.use(json.loads(STATE.read_text())["session_id"], mcp=True)


def test():
    s = get_session()
    r = s.execute("INSTAGRAM_GET_USER_INFO", arguments={
        "ig_user_id": "me",
        "fields": "id,username,name,account_type,followers_count,follows_count,media_count"})
    d = r.model_dump() if hasattr(r, "model_dump") else r
    print(json.dumps(d, indent=2, default=str))
    return d


def connect():
    """Connect Link via an unpinned IG-only session (a pinned session can't create links).
    After Chris authorizes, run `create` again so the session pins the new connection."""
    s = _client().sessions.create(user_id=USER_ID, toolkits=TOOLKITS)
    req = s.authorize("instagram")
    print(getattr(req, "redirect_url", None) or req)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "test"
    if cmd == "create":
        s = create_session(); print("session", s.session_id, "->", MCP_CONFIG)
    elif cmd == "test":
        test()
    elif cmd == "connect":
        connect()
    else:
        sys.exit(__doc__)

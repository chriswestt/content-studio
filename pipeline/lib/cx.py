"""Read-only Composio tool executor for Chris's connections (Composio project user).
usage: python cx.py SLUG '{"arg":1}' [toolkit]   -> prints JSON
Never use this for posting, commenting, DMs or edits."""
import json, os, sys, urllib.request
USER = os.environ.get("COMPOSIO_USER_ID", "YOUR_COMPOSIO_USER_ID")
ACCOUNTS = {k: os.environ.get("COMPOSIO_CA_" + k.upper(), "ca_YOUR_CONNECTION_ID") for k in ("youtube", "apify", "instagram", "googledrive")}  # set COMPOSIO_CA_<TOOLKIT> in .env
BLOCK = ("POST_", "PUBLISH", "COMMENT", "REPLY", "SEND", "DELETE", "UPLOAD", "CREATE_MEDIA", "UPDATE", "LIKE")

def key():
    return open(os.path.expanduser("~/.secrets/composio_api_key")).read().strip()

def run(slug, args, toolkit=None):
    s = slug.upper()
    if any(b in s for b in BLOCK) and not s.startswith(("YOUTUBE_LIST", "INSTAGRAM_GET")):
        raise SystemExit(f"blocked non-read action: {slug}")
    tk = toolkit or s.split("_")[0].lower()
    body = {"user_id": USER, "connected_account_id": ACCOUNTS[tk], "arguments": args}
    req = urllib.request.Request(f"https://backend.composio.dev/api/v3/tools/execute/{slug}",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"x-api-key": key(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)

if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {},
                         sys.argv[3] if len(sys.argv) > 3 else None), indent=1)[:20000])

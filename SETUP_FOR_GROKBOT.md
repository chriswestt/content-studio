# Set up Content Studio on your Grok Bot

This guide gives you the same setup we run: the Content Studio web app, the box pipeline (clip finder, reel and long-form editors, our Side head and Ads styles), and agents trained the same way.

**Fastest path:** do the two "You do this" steps, then paste the bootstrap prompt (section 3) into your Grok Bot.

## 1. You do this first (about 15 minutes, accounts only)

| Need | Why | Where |
|---|---|---|
| **Grok Bot** with its Linux box | Runs everything. The code expects `/workspace` and the user `box`, which every Grok Bot box has. | your Grok Bot |
| **Cloudflare account** (free plan works) + an API token with *Workers Scripts: Edit* and *R2: Edit* | Hosts the web app and stores uploads in private R2. | dash.cloudflare.com -> My Profile -> API Tokens |
| **xAI API key** | The first engine `bin/llm` uses: picking clips, reviews, writing. | console.x.ai |
| **Claude Code subscription** (Claude Pro or Max) | The styled edits (`pack-edit`) run Claude Code headless with file and shell tools. Grok's chat API can't write files, so these steps always use Claude. | claude.ai |
| Optional: **ElevenLabs** key | Sharper word timing for captions. The free local Parakeet/Whisper also works. | elevenlabs.io |
| Optional: **Composio** + your Instagram/YouTube connected | Read-only performance pulls, so the clip finder learns what works on *your* account. | composio.dev |

## 2. Give your Grok Bot the secrets safely

Ask your Grok Bot for a **secure form**, so the values never sit in chat. Have it save each value as its own file in `~/.secrets/` with `chmod 600`:

- `xai_api_key`
- `cloudflare_api_token` (also export it as `CLOUDFLARE_API_TOKEN` when running wrangler)
- `content_app_password`: the password you'll type to log in to your Studio
- `elevenlabs_api_key` and `composio_api_key`, if you use them

The bot generates `content_app_box_token` and `content_app_session_key` itself as random strings. See `.env.example` for every name the code reads.

## 3. Bootstrap prompt (copy and paste into your Grok Bot)

```text
Set up Content Studio on your box from the GitHub repo https://github.com/chriswestt/content-studio. Follow SETUP_FOR_GROKBOT.md section 4 exactly, in order.
Rules: never print, log or commit any secret value. Read secrets only from ~/.secrets files. Don't post anything to any social account.
Test every step before moving on, and quality never drops for speed.
When done, show me: the Studio URL, the output of bin/check-deps.sh, and a finished clip-finder test job.
Then read agent-training/README.md and set up my editor, strategist and social agents from the role files in agent-training/knowledge/agents/,
adapting the brand, voice and story files to me (ask me questions one at a time for anything personal).
```

## 4. What the bot runs (exact steps)

### 4.1 Get the code into the right places
```bash
git clone https://github.com/chriswestt/content-studio /workspace/content-studio-src && cd /workspace/content-studio-src
mkdir -p /workspace/pipeline /workspace/skills /workspace/knowledge ~/.claude/skills ~/.codex/skills /home/box/agent-data/workflows ~/.secrets
cp -rn pipeline/. /workspace/pipeline/
cp -rn skills/cli/* /workspace/skills/
for s in /workspace/skills/*/; do n=$(basename "$s"); ln -sfn "$s" ~/.claude/skills/$n; ln -sfn "$s" ~/.codex/skills/$n; done
cp -rn agent-training/knowledge/. /workspace/knowledge/
mkdir -p ~/.claude/creator-profile && cp -rn skills/creator-profile-example/. ~/.claude/creator-profile/   # replaced in 4.8
cp -rn skills/grok-bot/instagram-reel-spam skills/grok-bot/speaking-filter /home/box/agent-data/workflows/
# content-principles (third-party, no licence file, so it isn't copied into this repo; install it from its author):
mkdir -p /home/box/agent-data/workflows/content-principles && curl -fsSL https://raw.githubusercontent.com/aiwithremy/content-principles/main/content-principles/SKILL.md -o /home/box/agent-data/workflows/content-principles/SKILL.md
chmod +x /workspace/pipeline/*/run.sh /workspace/pipeline/setup.sh /workspace/pipeline/app/*.sh /workspace/pipeline/bin/* /workspace/pipeline/bin/linux-shims/* 2>/dev/null
```
After copying, also register `instagram-reel-spam`, `speaking-filter` and `content-principles` as Grok Bot skills with the bot's own skill tool.

### 4.2 System tools
```bash
sudo apt-get update && sudo apt-get install -y ffmpeg git curl jq   # ffmpeg 7.x with libass (captions)
command -v uv || curl -LsSf https://astral.sh/uv/install.sh | sh     # Python envs (3.13 main, 3.12 vision)
# Node 22 side by side at ~/.local/opt/node22 (the system node stays as is):
mkdir -p ~/.local/opt && cd ~/.local/opt && curl -fsSL https://nodejs.org/dist/latest-v22.x/ -o /tmp/n.html \
  && V=$(grep -o 'node-v22[0-9.]*-linux-x64.tar.xz' /tmp/n.html | head -1) && curl -fsSLO https://nodejs.org/dist/latest-v22.x/$V \
  && tar xf $V && rm -rf node22 && mv ${V%.tar.xz} node22 && rm $V
source /workspace/pipeline/bin/hf-env
npm install -g hyperframes@0.8.186        # pinned. Don't upgrade, and don't let hyperframes init reinstall skills.
hyperframes models install parakeet       # local word-level transcription
npx hyperframes doctor                    # must pass (it installs its headless browser if missing)
# Claude Code CLI: install with the official installer, then run claude login once (or save the OAuth token to ~/.claude/oauth_token).
```

### 4.3 Python environments + the cut engine
```bash
git clone https://github.com/evanbaker315/AttentionOS /workspace/AttentionOS
cd /workspace/AttentionOS && git checkout 89f67813ef22ac1aa549ffa6a0463fd6a1fcd6c1   # the version we run (MIT)
/workspace/pipeline/setup.sh             # builds /workspace/pipeline/.venv (3.13) and downloads face-yunet, whisper-base.en, Montserrat
/workspace/pipeline/bin/check-deps.sh    # builds bin/linux-shims/.venv-vision (3.12: OpenCV, MediaPipe, Playwright...). It must end with "deps: ok"
```
The face models are already in `pipeline/bin/linux-shims/`. The Linux shims stand in for the Mac-only parts of the Creator Skill Pack: `swiftc` maps to OpenCV/MediaPipe, and the VideoToolbox encoders map to libx264.

### 4.4 Cloudflare Worker + private R2 bucket
```bash
cd /workspace/pipeline/app/worker
cp wrangler.toml.example wrangler.toml            # set name, account_id, bucket_name
export CLOUDFLARE_API_TOKEN="$(cat ~/.secrets/cloudflare_api_token)"
npx wrangler r2 bucket create YOUR_BUCKET_NAME     # private. Never turn on public access.
head -c 48 /dev/urandom | base64 | tr -d '/+=' > ~/.secrets/content_app_box_token
head -c 48 /dev/urandom | base64 | tr -d '/+=' > ~/.secrets/content_app_session_key
chmod 600 ~/.secrets/*
printf '%s' "$(cat ~/.secrets/content_app_password)" | sha256sum | cut -d' ' -f1 | npx wrangler secret put APP_PASSWORD_SHA256
npx wrangler secret put SESSION_KEY < ~/.secrets/content_app_session_key
npx wrangler secret put BOX_TOKEN   < ~/.secrets/content_app_box_token
npx wrangler deploy                               # prints https://content-studio.<your-subdomain>.workers.dev
```
Keep `wrangler.toml` out of git (it holds your account ID). Before each redeploy, back up the live version so you can roll back with `npx wrangler rollback`.

### 4.5 Point the box at your Worker and start it
```bash
cd /workspace/pipeline
grep -rl 'YOUR_SUBDOMAIN.workers.dev' app README.md | xargs sed -i 's#content-studio.YOUR_SUBDOMAIN.workers.dev#content-studio.<your-subdomain>.workers.dev#g'
app/ensure.sh          # starts the supervised box agent. Safe to run any time.
tail -n 20 app/agent.log
```
Open the Worker URL and log in. The top right should say **box online**.

### 4.6 Keep it alive (Grok Bot routines)
Box restores wipe `.venv`, `~/.cache/attentionos` and `~/.cache/hyperframes`, and kill running processes. Create these routines:
- **Every 30 minutes:** run `/workspace/pipeline/app/ensure.sh`. It rebuilds anything missing and restarts the agent.
- **Daily, optional:** run `/workspace/pipeline/perf-log/run.sh` (or `content-pull/run.sh`) to refresh real Instagram numbers, then `/workspace/pipeline/clip-finder/run.sh learn`.
- **Daily, optional:** a morning reel-script routine for the Content Strategist, using `agent-training/knowledge/agents/content-strategist/ROLE.md` and the playbooks.

### 4.7 Test end to end
1. Upload a short talking-head clip, then run **Reel auto-edit**. You should get a 9:16 captioned MP4.
2. Upload a published long-form video, then run **Clip finder** (6 clips). You should get `clip_01_*.mp4` and up, plus `clips.md` and `picks.json`.
3. Run a **styled edit** (*Side head*, which is scripted, or *Ads*, which uses Claude Code + HyperFrames). This proves Claude Code + HyperFrames work.
4. Check that the per-job **Export to Desktop** button saves only that job's videos into one folder.

### 4.8 Make it yours (this is what "trained" means here)
The agents learn from files, not from model fine-tuning. Swap in your own versions, keeping the **same paths** so the code still finds them:
- `/workspace/knowledge/businesses/aiob/brand/chris-west-voice-guide.md`: your voice. The clip finder reads this exact path (`clip-finder/prompt.md`). Rename it and update `prompt.md` if you like.
- `/workspace/knowledge/businesses/aiob/content/strategy/`: your content strategy. Keep `speaking-psychology/`, since it is general.
- `/workspace/knowledge/businesses/aiob/content/pipeline/performance/` and `clips/`: start empty. They fill from your own account and posted clips.
- `~/.claude/creator-profile/`: edit `profile.json` and `notes/` with your brand, fonts and camera setup.
- `/workspace/knowledge/businesses/aiob/story/`: your story bank.
- The dashboard brand lives in `pipeline/app/worker/index.html` (colours) and `assets/` (icon, wordmark, style previews).

## 5. Agents to create (same team shape we run)
| Agent | Role file | Does |
|---|---|---|
| Content Editor | `agent-training/knowledge/agents/content-editor/ROLE.md` | Owns the Studio and the edits: styles, captions, quality checks, HyperFrames on Linux. |
| Content Editor 2 | `.../content-editor-2/ROLE.md` | Splits batches with the Content Editor, to the same standard. |
| Content Strategist | `.../content-strategist/ROLE.md` + `playbooks/` | Daily reel scripts, hooks, outlier research, feedback from real numbers. |
| Social Media Manager | `.../social-media-manager/ROLE.md` | Posts, stories and account numbers, and feeds results back to the strategist. Never posts without the owner's yes. |
Put them in one group chat. Edit each role file's names, handles and links to match your team.

## Troubleshooting
- **Job stuck on "review" or "picking"**: no AI engine answered. Check `~/.secrets/xai_api_key` and that `claude -p "hi"` works. `bin/llm` gives Grok up to 420 s, then Claude, and kills stalled calls.
- **"whisper_unavailable" / Side head fails**: run `source /workspace/pipeline/bin/hf-env && hyperframes models install parakeet`.
- **Box offline**: run `app/ensure.sh`, then check `app/agent.log`. The token in `~/.secrets/content_app_box_token` must match the Worker's `BOX_TOKEN`.
- **Out of memory**: only one video job runs at a time. Long-form renders one part at a time. Use a box with 16 GB or more.
- **YouTube links**: the box can't download from YouTube (bot check). Upload the file instead.

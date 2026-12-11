# Skills

- `cli/`: SKILL.md skills for Claude Code, Codex and Grok Build. Install them to `/workspace/skills/<name>` and symlink them into `~/.claude/skills` and `~/.codex/skills` (SETUP_FOR_GROKBOT.md 4.1). The Content Studio runs the styled edits through `pipeline/pack-edit`.
  - HyperFrames engine (Apache-2.0, see `cli/NOTICE-HyperFrames.txt`): hyperframes, -animation, -audio, -cli, -core, -creative, -keyframes, -registry, -studio. These render the styled edits.
  - `watch` (MIT, licence inside): watch any video (link or file), with frames, transcript and answers to questions about it.
  - Our own: `side-head-captions` (OpenCV YuNet + libass, scripted) and `ads-reel` (direct-response ad style).
  - **Not included:** the 21 Creator Skill Pack editing-style skills (third-party; left out of this public copy on the owner's decision). `pack-edit` still knows their names, but if one is requested and not installed it stops with a clear "not installed" message. If you own or license that pack, copy its skill folders into `/workspace/skills/` and they work as before.
- `creator-profile-example/`: our `~/.claude/creator-profile`. Edit it with your own brand, fonts and camera setup.
- `grok-bot/`: Grok Bot workflow skills.
  - `instagram-reel-spam` (uses `pipeline/bin/instagram-reel-spam`).
  - `speaking-filter`.
  - **content-principles**: the short-form psychology skill by Remy Gaskell, https://github.com/aiwithremy/content-principles. It has no licence file, so it's linked rather than copied. Install it to `/home/box/agent-data/workflows/content-principles/SKILL.md`; the clip finder reads that path.

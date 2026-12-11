# pack-edit
`pack-edit/run.sh VIDEO --style <skill> [--title T] [--notes "direction"] [--out DIR] [--dry]`

Edits a RAW take in one of the Creator Skill Pack styles (HyperFrames, installed in `/workspace/skills`, linked into `~/.claude/skills`).
Claude Code does the edit headless through `bin/llm` (Opus 4.7 → Codex), in build-first mode, from the profile in `~/.claude/creator-profile/`.
Output: preview `.mp4`, `report.md`, `task.md`, `agent.md` in `out/pack/<date>_<stem>/` (or `--out`). Refuses the VSL, main body and posted reels.
Styles: see `STYLES` in `pack_edit.py`. Linux setup: `source /workspace/pipeline/bin/hf-env`. Role/how-to: `/workspace/knowledge/agents/content-editor/ROLE.md`.
Content Studio: a reel job with `options.style = "<skill>"` runs this instead of reel-edit (box side ready 2026-10-22; Worker UI not deployed yet).

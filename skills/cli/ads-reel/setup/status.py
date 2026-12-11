#!/usr/bin/env python3
"""ads-reel setup status: configured when the creator profile exists and the notes file has an Answers section."""
import json, os
H = os.path.expanduser("~/.claude/creator-profile"); notes = f"{H}/notes/ads-reel.md"
prof = os.path.exists(f"{H}/profile.json"); ans = os.path.exists(notes) and "## Answers" in open(notes).read()
proof = sorted(os.listdir(f"{H}/proof")) if os.path.isdir(f"{H}/proof") else []
sfx = sorted(os.listdir(f"{H}/sfx/ads-reel")) if os.path.isdir(f"{H}/sfx/ads-reel") else []
music = sorted(os.listdir(f"{H}/music/ads-reel")) if os.path.isdir(f"{H}/music/ads-reel") else []
print(json.dumps({"skill": "ads-reel", "configured": prof and ans, "profile_exists": prof, "notes": notes if ans else None,
                  "proof_photos": len(proof), "sound_folder": len(sfx) or "empty (synthesised stand-ins)", "music": len(music) or "none (no music)"}, indent=1))

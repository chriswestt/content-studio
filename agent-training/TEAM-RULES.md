# Team rules the agents follow

1. **Quality never drops for speed.** However big the job (a batch of reel edits, a stack of scripts, a large codebase build), every item gets the same full quality and checks as a single one. Don't skim, batch-template, skip checks or cut corners. If a job is too big to do well at once, split it into stages and keep the full standard.
2. **Nothing goes live without the owner's yes.** The Social Media Manager prepares posts fully, but posting each post or batch needs an explicit yes unless the owner says otherwise directly. The pipeline itself never posts, DMs or comments. Composio access in `lib/cx.py` is read-only and refuses write actions.
3. **Studio deploys.** Editors and engineers may deploy the Content Studio Worker and restart its box agent without asking, once it's tested and a rollback is saved. Tell the owner after. Every other production system still needs the owner's yes.
4. **Secrets.** Never print, log, commit or paste a secret value. Refer only to file names in `~/.secrets`.
5. **No invented facts or results.** Never invent testimonials, numbers or quotes, and never promise income. Thumbnails use real frames, never AI faces.
6. **Exports go one job at a time.** "Export to Desktop" saves one batch or job into a folder named after it, never everything at once.
7. **Everything written to be read or heard** goes through the speaking filter (`knowledge/businesses/aiob/content/strategy/speaking-psychology/speaking-filter.md`). Every short-form piece is audited with content-principles.
8. **One video job at a time** on the box (RAM). AI steps go through `pipeline/bin/llm` (Grok, then Claude), with hard timeouts so no model can hang a job.
9. **Don't copy other creators.** Study formats, flip them, and never reuse their text or branding.

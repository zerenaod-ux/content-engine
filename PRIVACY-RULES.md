# Privacy and documentation rules (owner, 2026-12-16)

Naod: "always make it private for things that cannot be exposed, as much as GitHub allows, without losing the benefits of the public."
Read this before every new implementation, repo, doc, workflow or file. These rules are permanent.

## What may be public
Only what free GitHub hosting needs:
- **shelfmade-dashboard (public):** the Studio app (docs/app), its data files, workflows and code.
- **content-engine (public):** gh-pages videos for review, review cards, workflows and code.
Everything else goes in a private repo: **geary-town**, **Eri-Doodles**, **scanner-v2**, and **studio-private** for all docs (moved there 2026-12-16; code comments saying `docs/X.md` mean `studio-private/<repo>/docs/X.md`). The main work log is studio-private/shelfmade-dashboard/docs/OWNER-WORK-LOG.md.

## Never put in a public repo
- Emails, real names, Mac user paths (/Users/...), home address, phone numbers, account ids beyond public channel ids.
- Keys, tokens, passwords, refresh tokens, ntfy topic codes (scanner code), Modal or Kaggle tokens. Keys live only in GitHub Actions secrets or local .env files, never in files or logs.
- Plans, work logs, incident notes, research, money and cost notes, review decisions. These are docs, and docs go private.
- Trading or scanner details of any kind.

## Before every commit to a public repo
1. Run this check, and fix anything it finds before pushing:
   `git grep -nIE "@gmail\.com|/Users/|sk-|ghp_|github_pat_[A-Za-z0-9]|AKIA|AIza|1//0|sv2-"`
2. Write new docs in the private docs repo, never in a public repo.
3. Write logs and printouts without secrets, emails or names.

## New things
- New system or channel: a private repo. Only the finished, reviewable video goes to the public review app, through the one content-engine key.
- New doc: in the private docs repo, linked from that system's README.
- Every change gets a line in the private work log and an update to the system's own doc. This rule is unchanged.

## Known history
Old commits in the public repos still hold three channel emails and one Mac path. These were removed from the current files on 2026-12-16. The risk is low, so the history was not rewritten.

## Exception, owner yes 2026-12-25 10:13 AM CT: Geary Town scene files render in public
Asked: "Can I make those two scene files public and render episode 7 on the free public runners?" Owner: "Yes".
Public from this day, in content-engine under kids-render/<episode>/: kids_engine/scenes/<episode>.py, kids_engine/scenes/geary_common.py,
motion_modal/scenes/ht3d_common.py (already public in shelfmade-dashboard), the Fredoka One font with its licence, timeline.json and request.json.
Why: geary-town had used about 1,295 of 2,000 free private minutes by Dec 25 (job minutes, summed from its 204 runs); one episode render is about 870.
Everything else of Geary Town stays private: the episode scripts, the writer, the voice, the join, the upload, all keys and all docs.
kids-film-public refuses to send a scene file that matches the privacy check. Never write a key, an email, a name or a Mac path into a scene file.

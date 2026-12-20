# Working rules

Read and follow PRIVACY-RULES.md before any change (owner rule, 2026-12-16). Run its check before every push to a public repo. New docs go to the private docs repo.

Docs and the work log live in the PRIVATE repo zerenaod-ux/studio-private (moved 2026-12-16). Never add docs here.

## Variety guard: covers and titles always different (owner, 2026-12-20 2:49 to 2:52 PM CT) — STRICT

Covers (the picture shown before anyone clicks) and titles must never look alike, Shorts and long videos, every channel.
The YouTube upload steps live in shelfmade-dashboard and geary-town and call `systems/shared/variety_guard.py` there.
Anything here that books or uploads a video (Buffer included: set `thumbnailOffset` to a frame that differs) must follow
the same rule. Never turn it off without the owner's word.

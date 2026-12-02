# Production health update — December 2, 2026 (America/Chicago)

## Current state

The How It Ticks visual-capacity change is on main. When existing supported visuals are exhausted, a scheduled or automatic recovery run may ask the isolated machine writer for a new component. Its code must pass the allow-list and sandbox; its movement is measured; listed parts must visibly affect the frame; and picture detail, motion, color, and framing checks run before registration. The full-history novelty and reservation checks remain mandatory. Validated specs are saved to the machine registry. The lower-quality kit-recipe fallback remains paused.

The focused visual-expansion regression initially failed because its workflow omitted `edge-tts`, which is imported through the production renderer even though the focused tests do not create audio. I added the missing test dependency. The rerun passed on December 1 at 7:10 p.m. Chicago time. The wider shared How It Ticks suite was still running at the last check.

**No new video has completed under this expansion.** The latest recorded automatic factory build before these changes was held because no unused supported visual remained. The new path is implemented and its focused checks pass, but it is not proven until a scheduled build chooses a novel subject, renders, passes media and inspection checks, and creates a Studio review card. Manual Studio approval remains required; nothing auto-publishes. The full-video pipeline remains separate.

The finite candidate bank now has 18 vetted concepts after known previously covered ideas were removed or replaced; it was not enlarged. If all candidates are exhausted or fail validation, the system must hold instead of repeating or making an unrelated video.

## ShelfMade TikTok incident — December 1

The root cause and production correction are documented in [the incident record](https://github.com/zerenaod-ux/shelfmade-dashboard/blob/master/docs/SHELFMADE-TIKTOK-INCIDENT-2026-12-01.md). The publisher previously assembled YouTube first and cut the daily batch at the shared cap, starving TikTok. Buffer then rejected further creates at its observed 10-scheduled-post limit, but the publisher still exited successfully, so the failure alert did not fire.

The publisher now balances work by earliest due time, uses the observed queue limit, and exits as failed after recording partial handoffs when Buffer rejects a create. The regression workflow passed December 1 at 6:55 p.m. Chicago time. **This proves the code checks, not that TikTok has resumed posting:** no new TikTok post was scheduled during the fix, and the next real publisher run must confirm a successful handoff. The existing alert monitors failed publisher workflows; it does not guarantee notice of a platform-side event that is not reported by the publisher.

## Older status notes

The material below was kept as historical evidence. Its dated “current” descriptions predate the December 2 update above and may describe superseded settings or systems. Use current workflow files, latest run logs, and live Studio records for present status.


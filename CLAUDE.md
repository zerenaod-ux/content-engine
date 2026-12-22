# Working rules

Read and follow PRIVACY-RULES.md before any change (owner rule, 2026-12-16). Run its check before every push to a public repo. New docs go to the private docs repo.

Docs and the work log live in the PRIVATE repo zerenaod-ux/studio-private (moved 2026-12-16). Never add docs here.

## Variety guard: covers and titles always different (owner, 2026-12-20 2:49 to 2:52 PM CT) — STRICT

Covers (the picture shown before anyone clicks) and titles must never look alike, Shorts and long videos, every channel.
The YouTube upload steps live in shelfmade-dashboard and geary-town and call `systems/shared/variety_guard.py` there.
Anything here that books or uploads a video (Buffer included: set `thumbnailOffset` to a frame that differs) must follow
the same rule. Never turn it off without the owner's word.

## How It Ticks: always Andrew, never a question opener (owner, 2026-12-20 6:23 PM CT)

publish/ht3d_voice_gate.py runs on both How It Ticks delivery paths and refuses a card or a file that is not Andrew
(voice median above 160 Hz) or opens with a question word. ce_publisher.py books a 3D film only when videos.json marks it
voice "andrew". Buffer keeps the file a post was booked with: after a voice change, swap booked posts with
ce-swap-voice-posts (same slot).

Update 2026-12-22 5:27 AM CT: the normal delivery (publish/ht3d_cpu_deliver.py) ran the gate but never WROTE the mark, so
every new film was held by the bookers. The spinning top sat approved and unbooked from Dec 21 although its file measured
124 Hz (metric: median voice pitch inside the timeline's voice windows). Now ht3d_voice_gate.voice_mark() marks a film
voice "andrew" (with voice_hz) only when the pitch was really measured at or under 160 Hz. Four films were marked by hand
from their release files the same day: spinning top 124, garage door 125, differential 124, pull starter 120.3 Hz.
tests/delivery/test_voice_mark.py fails if an approved new film is left unmarked.

## Tests: one command (2026-12-21, about 11:45 PM CT)

`python3 tools/test_all.py` runs every test file under `tests/`, each in its own process, offline, with the cinematic
look installed. The `test-all` workflow runs it on every push that touches Python and once a day. It is the referee:
`offline-checks` runs only on pull requests and had not run since 2026-11-20 (run 44666393474), because work goes
straight to main.

A test that must stay red for a known reason goes in `tests/KNOWN-RED.json` with its class and its reason. Never delete
a test and never loosen a gate to get it green. The why and the numbers are in the private docs repo, PLATFORM.md,
"Test health, part 2".

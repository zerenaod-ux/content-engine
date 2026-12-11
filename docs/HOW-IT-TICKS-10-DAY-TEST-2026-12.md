# How It Ticks: 10-day test of the 30 authored videos (Dec 11 to Dec 21, 2026)

Owner decision, Dec 11, 2026, 2:06 PM CT. This file records how the current videos are made, what the owner noticed, the test plan, and what to change for the next round. Read it before changing the How It Ticks format.

## 1. How the current videos are made
1. **Machine.** Each video shows one hand-built machine: a Python drawing module in `studio_lib/<key>.py` plus a spec in `machines/<key>.json`. The spec holds the facts, the eight actions and a motion contract that says which parts must move or stay still in each beat.
2. **Script.** Each machine has a hand-written plan in `data/scenes/authored-plans.json`: title, hook and eight spoken beats (intro question, cutaway, drive, response, hold, repeat, limit, payoff). Authored plans skip the free AI writer, editor and fact check, which kept hitting daily limits (`studio_lib/authored.py`).
3. **Rules.** `director.validate` checks every script: 8 beats of 6 to 16 words, 75 to 105 words in total (about 30 to 35 seconds), a title that starts with How or Why, and a spoken motion cue in the cutaway and payoff beats (`studio_lib/short_format.py`).
4. **Look.** Bright studio backdrop (sky, mint, peach, lilac or sand), no speech subtitles, a small "Working model · simplified" label (`studio_lib/cinematic.py`, `CE_SPEECH_CAPTIONS`).
5. **Render.** `.github/workflows/how-it-ticks-factory.yml` renders one video at a time (about 20 to 25 minutes each). After a successful video it starts the next one while unused authored machines remain. Authored plans are not held back by the daily target of 3 (`studio_lib/factory_slots.py`).
6. **Review.** Each video lands in the owner's review app. The owner approves it before it posts.

Machine list and duplicate checks: `docs/AUTHORED-PLANS-2026-12-11.md`.

## 2. What the owner noticed (Dec 11)
- The videos look good.
- They are **too short and not detailed enough**. Each one explains one small, specific step instead of the whole machine, so they are not very interesting to watch.

Why this happens: the format allows only about 30 to 35 seconds and eight short beats, and each beat may name only the part shown in that beat. That leaves no room to explain the whole machine: what it is for, all its main parts, and the full chain from input to result.

## 3. The test (Dec 11 to Dec 21, 2026)
- Post all 30 authored videos as they are. Do not change the format during the test, so the numbers stay comparable.
- About 3 videos a day for 10 days.
- Track for each video: views, average view duration and percent viewed, likes, comments and new subscribers (YouTube Studio or vidIQ), plus Instagram reach.
- Compare with the channel's earlier videos. On Dec 11 the channel had about 7,504 views and 9 subscribers in total.

## 4. Decision on Dec 21
- **If the videos hold viewers and grow the channel:** keep the format, and make new machines the same way.
- **If they do not:** switch to the longer, fuller format in section 5 for the next round.

## 5. Ideas for the next round (owner's direction: explain the whole machine)
- Longer videos: about 45 to 60 seconds, with 10 to 12 beats and about 130 to 170 words. `short_format.py` and the video length limit (`SECONDS=(25,45)`) would both need to change.
- Open with what the machine does in daily life, then walk through every main part in order from input to result, then show the full cycle once more at normal speed.
- Allow beats that name two or three parts and how they connect, not just one part.
- Keep the bright look and no subtitles unless the test shows the opposite.
- Test 3 to 5 videos in the new format before changing the whole system.

## 6. Status when this was written
- 30 authored machines and scripts exist; all pass the script rules, motion, visibility and overview checks.
- 11 videos were finished by about 2:05 PM CT on Dec 11, and the 12th was rendering; the rest render one after another into the review app.
- Fixes made today: bright look and no subtitles; the chain keeps going past the daily target; a simpler spoken cue for the tape measure after the speech check failed on it.

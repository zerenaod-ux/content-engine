# Production health update — December 9, 2026 (America/Chicago)

## How It Ticks: what changed

- **Machine foundry** (`machine-foundry.yml`): writes new machines ahead of time, once a day at 04:23 UTC, target 6
  ready. Each AI-written machine must pass the director's own visibility test and an art-director vision judge
  (`beauty_judge.py`, looks-like and beauty at least 7 of 10). Ideas come from a 150+ idea bank
  (`machine_ideas.py`); a failed idea rests 3 days, and only failures under the current writer version count.
  December 10: the judge now asks Google which flash models the key can use before the fixed names, gives a busy
  model (429 or 5xx) one more try after 20 seconds, and names every model's answer when none replies. On December 10
  at 04:55 UTC a machine that passed every other check was lost: the judge's last model answered 404, and the same
  morning the factory's Gemini calls got 404 and 503, so the old error hid which model was busy.
- **Hand-built machines added:** planetary gears, drum brake, Wankel engine, pumpjack (each with tests).
- **Builds only use stocked machines.** With none ready a build holds as "Waiting for the machine foundry" and
  starts the foundry, instead of failing and retrying.
- **Machines are no longer burned by failures.** A build that fails before making a video gives its machine back.
- **Heartbeat** (`heartbeat.yml`): a self-renewing 10-minute loop, because GitHub schedules ran only 9 of about
  288 expected recovery slots in 3 days. Recovery, autopilot and publish-verify also restart it.
- **Short format:** 25 to 45 seconds, 75 to 105 words (`short_format.py`). The two best Shorts were 39 s and 48 s;
  57 to 58 s Shorts got 82 to 97 views.
- **Titles:** `safe_title` falls back to "How a {machine} Works" when the AI title fails; the director now has 7
  tries instead of 4.
- **Workflow renamed** `content-engine.yml` to `how-it-ticks-factory.yml` (stopped a notification flood).

## Current blocker

Free AI capacity. On Dec 9 the 12:35 PM build (run 48375669197) stopped with "free request/time budget exhausted":
Groq hit its 200,000-token daily cap, OpenRouter and the keyless service returned 429, Gemini returned 503.
Finished stages stay cached for the next run.

**Fixed Dec 9 evening:** about 30 workflows across all systems share one Groq key, and Groq's free daily cap is
per model. How It Ticks always asked `openai/gpt-oss-120b` first, and on its daily cap ("tokens per day (TPD)")
put ALL of Groq on cooldown for up to an hour. Now a per-model daily cap only skips that model
(`providers.daily_model_cap`, `providers.exhaust`) and the build moves to the next Groq model (Llama 3.3 70B,
Qwen3 32B), each with its own daily allowance. Short per-minute limits still cool the service down as before.
Test: `tests/studio/test_daily_model_cap.py`. Also fixed: three test fixtures still used the old long format.

**Proof run 48419954410 (Dec 9, 4:25 PM):** the AI stage worked (Groq answered; one per-minute 429 was correctly
not treated as a daily cap). The build then stopped at the picture check: the stocked machine `clothespin` (from the
Dec 8 batch of 12 older specs) has 110 shades and fills 13% of the frame. A local run of the same check on all 7 ready
machines: clothespin fails, the other 6 pass (416 to 796 shades).

**Fixed:** clothespin is switched off (`production_enabled: false`, reason recorded). The foundry now runs the
production picture check on every stocked machine that has no passed check on record (`machine_foundry.audit_stock`)
and switches off any that fail, so a build never picks a machine that cannot pass. Ready machines now: 6.

A paid AI key remains the reliable fix for daily posting.

## Channel numbers (vidIQ, Nov 1 to Dec 9)

15 Shorts, 5,320 views, 4 subscribers; about 90% of views from the Shorts feed; almost no shares.

## Plan

1. Add a paid AI key (owner decision); then daily builds stop depending on free quotas.
2. Keep Shorts at 30 to 45 s with a concrete question title, like the best performer "How Turning a Handle Lights a Lamp".
3. Connect the Doodles, MindLore and ShelfMade channels to vidIQ (on hold by the owner) and study what gets shares.
4. Watch each foundry run: ready machines should stay at 6.

# Production health update — December 2, 2026 (America/Chicago)

## Current How It Ticks state

## Live check — December 1, 2026, 9:12 p.m. Chicago

The latest automatic How It Ticks proof (run 46799800029) is still in the system-selected topic/component step; it has not produced a render or Studio card. Its preceding attempt held three candidate components for real structural problems (missing safe math import, hidden/incomplete required parts, or too little measurable movement). The durable ledger now records rejected ideas so the generator does not loop on them. A safe automatic math-import normalization has since been added (commit 7ca2d66); the visual-expansion regression passed (run 46800458359), while the full shared suite is still running (run 46800485926). The current proof was started before that math-import fix, so it does not verify the new code.

A separate scheduled How It Ticks publisher run (46798446374) failed because Buffer could not read the approved video URL for YouTube, Instagram, or TikTok. It saved its state and surfaced failure rather than treating those handoffs as success. No new post was created by this check.

ShelfMade's TikTok publishing fix is committed and regression-tested, but not yet confirmed by a live post. Its next scheduled publisher run is expected around 9:40 p.m. Chicago. The earlier silence was caused by unfair platform ordering and Buffer's 10-post scheduled limit being reported as success; the new code distributes due posts fairly and fails visibly on rejected handoffs so the alert workflow can notify.

The automatic visual-capacity path is on main. A real automatic run selected and installed a generated retractable-pen visual, then the director rejected the story before narration or rendering: its opening was not a concrete question, it described the scene presentation, and some beats did not name the visible part/action. No video or Studio card was created. Inspection also found an unsupported gear claim in that generated pen spec.

The generated component now has a durable production-readiness flag; the pen spec is held out of topic selection until corrected. The scene writer’s targeted repair now recognizes these beat-level errors and requests only the failed lines using the saved facts, while preserving all strict factual, motion, duration, and no-repeat gates. Newly generated machines must also pass the director’s same required-part visibility preflight before persistence; this closes the gap that let an invisible pen button pass the looser machine writer checks. A regression checks that a held component cannot be selected and that its preflight failure remains visible. The stricter code passed the full 223-test Studio suite on Dec 1, 2026 at about 8:35 p.m. Chicago time (run 46795197063); the focused visual-expansion regression also passed (run 46795169476). The next automatic proof (run 46796220004) failed before topic reservation/rendering: the candidate machine writer spent 10 attempts on one concept, structural checks rejected it, and fallback AI providers were rate-limited. It also exposed a missing output-directory creation in the new shared visibility preflight. The code now creates that directory, tries up to three distinct candidate concepts with three structural attempts each, persists deterministic candidate rejections by prompt version, and leaves provider outages retryable. Automatic `auto` pushes now receive bounded fresh-topic recovery. These fixes still need cloud regression and another video proof.


## Earlier visual-capacity history

On Dec 1, a scheduled factory found no unused supported visuals and correctly held rather than repeating one. A focused regression then added history-aware candidate screening and passed (run 46787042109); the shared suite passed (run 46787041894). One earlier attempt stopped after all selected topics failed the no-repeat gate, and proof run 46787134980 installed the pen visual but failed scene planning before narration/rendering. That unfinished reservation was released and no card was created.

The candidate bank contains 18 ideas, not 18 proven visuals. The pen visual is quarantined because its facts include an unsupported gear claim and its button fails the production visibility preflight. Automatic `auto` pushes now receive the same bounded fresh-topic retry as scheduled runs; explicit topic requests are not silently replaced.

## Current ShelfMade TikTok state

The Dec 1 incident record explains why TikTok stopped receiving new scheduled posts and why no alert fired: the publisher cut its daily batch in YouTube-first order, while Buffer silently rejected writes after the observed 10-post channel limit. The publisher correction is on master; its fairness regression passed (run 46782948905).

It now chooses the earliest-due cross-platform items, respects the observed cap, and exits failed on rejected Buffer handoffs so the existing alert workflow can see them. The phone alert checks failed publisher runs every 30 minutes. **A passing regression is not a successful TikTok post:** the next real publisher run must confirm TikTok appears in Buffer before service is considered restored. No new social post was manually scheduled during this work.

[How It Ticks visual-capacity record](AUTOMATIC-VISUAL-CAPACITY-2026-12-01.md) · [ShelfMade TikTok incident record](https://github.com/zerenaod-ux/shelfmade-dashboard/blob/master/docs/SHELFMADE-TIKTOK-INCIDENT-2026-12-01.md).

## Older status notes

The material below was kept as historical evidence. Its dated “current” descriptions predate the December 2 update above and may describe superseded settings or systems. Use current workflow files, latest run logs, and live Studio records for present status.


## Dec 10: approved video stuck on its title
- "Why a Bascule Drawbridge Lifts for Ships" (ce-20261117-0234-p4) was approved but skipped on every publisher run: the title had no emoji at the end.
- Fix: `ce_publisher.repair_title` adds the house emoji when it is missing (or keeps only the last of several) and posts it. Other title-rule failures are still skipped.
- Test: tests/test_publisher_title_repair.py.

## Dec 10: build-up opening
- Every fifth video (build-up hook style) now assembles its machine part by part in the opening beat. See docs/vidiq/how-it-ticks-viral-study-2026-12-10.md.

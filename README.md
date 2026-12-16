## New studio look and script editor — December 8, 2026

> Read PRIVACY-RULES.md before any change: what may be public, what must stay private.


The owner skipped the pulley video because it looked plain and the explanation was not exciting.

- `studio_lib/cinematic.py` renders the same tested geometry with real depth, smooth metal, reflections, soft shadows, a polished floor and glow. Machine authors change nothing. Covers show as clear acrylic, so the machine is visible from the first second. The camera opens close and pulls back, and frames each machine to fill the screen. Each machine has its own studio colour.
- The factory job sets `CE_REQUIRE_LOOK=1`: if the renderer is missing, the job stops instead of making a plain video. `CE_LOOK=plain` gives the old look for comparison.
- `studio_lib/editor.py` scores each script for curiosity, clarity and payoff, and rewrites weak ones before voice and render. A rewrite is kept only when it is valid and scores higher. Facts, action order and the fact audit are unchanged.
- Screw threads are now one true spiral, and wheels have seamless rims.
- Not proven yet: a full cloud run with voice, and the owner's verdict. The picture check cannot judge beauty.

## Factory request storm and broken machine files — December 8, 2026

- Recovery now shortlists due retries from its checkout. Before, every check read all 303 saved job files through the GitHub API. It also no longer runs after a factory run that was only cancelled while waiting in line.
- A resumed plan is audited before voice and render, where it can be repaired. Before, its first audit could run after the full render and throw the finished video away.
- Nine specs added on December 8 overrode machines that already worked, or could not load. They are in `machines/_drafts/`, so the built-in versions are active again. `differential_gear` is also there: its drawing is not a working differential yet.
- `ball_bearing` and `centrifugal_governor` were rebuilt with exact geometry and valid specs. They pass the motion, visibility and picture checks locally. No cloud run or video has proven them yet.
- Not fixed here: something outside this repository keeps starting `scene-factory` under the owner's account.

## Latest verified production state — December 1, 2026

The most recent new How It Ticks short remains “Why Egg‑Beater Blades Spin Faster Than Crank” (November 28). The November 29 compilation is not a new original video. On December 1 the factory correctly held because the registered, unused visual catalog was exhausted.

**Capacity expansion is now implemented on main:** scheduled and bounded-recovery runs can ask the isolated machine writer to create a new original visual component, measure its motion, prove listed parts are visible, and pass the picture-quality check before installing it. Existing originality and Studio approval rules remain enforced. Generated component specs are persisted in the machine registry for later runs. Regression checks are in the cloud; the first successful scheduled generation and Studio delivery are still unverified. See [current health and failure evidence](docs/SYSTEM-STATUS.md) and [the production planner](docs/PRODUCTION-PLANNER.md).

## ShelfMade publishing investigation — December 1, 2026

ShelfMade TikTok stopped receiving new Buffer bookings because the publisher trimmed its daily allowance after ordering channels YouTube-first; TikTok did not get a fair turn. Buffer rejections were printed while GitHub still marked the workflow successful, so the alert job saw no failure. A fairness fix, explicit failed-handoff status, and matching queue limit are on ShelfMade main; its regression workflow is running. No new post was sent as part of the investigation. See the ShelfMade repository's incident note.

## Owner-selected narrator — November 19

The owner selected **clean Heart** after comparing audio samples. Future generation uses the fixed Heart voice, speech-only mixing and a 40 Hz cleanup filter to remove waveform offset/low-frequency rumble. Older speaker caches are rejected. Existing videos and publishing decisions remain unchanged. Rollout verification is in progress on the voice/camera change branch.

## Voice and camera refinement — November 19

Prepared clean speech-only mixing, slower fixed-speaker delivery and closer spoken-action-linked component framing for future videos. Existing finished media stays intact. Branch verification and audio audition are required before production rollout; human naturalness is not claimed from code tests. See [scope and evidence](docs/VOICE-AND-SPOKEN-CAMERA.md).

# How It Ticks (formerly "Content Engine")

**Latest completed work — November 19:** two original visual families and stronger causal-story/motion gates are live. The system generated the new **49.8-second float-valve video** with the approved fixed narrator and delivered Studio card 60. Media and motion evidence pass; the card records a small refill-valve timing note. Owner approval remains manual. No old video was recreated. The combination lock is built and geometry-tested, with no production film yet. [Detailed evidence, corrections and limits](docs/CAUSAL-CAPABILITY-EXPANSION.md).

**New capability work (November 19):** two original visual families—tank float control and a three-wheel gated padlock—are implemented with causal story checks, exact-timeline movement/held-state evidence and targeted model repair. Local checks pass; cloud verification and the first automatic new-video proof remain pending. The fixed narrator, no-repeat ledger and manual publishing approval remain in force. [Scope and evidence](docs/CAUSAL-CAPABILITY-EXPANSION.md).

**Narrator update (November 19):** future How It Ticks shorts and full videos use one fixed stock narrator (`am_fenrir`) with varied delivery pacing. Retries keep that identity instead of switching speakers. Existing videos remain unchanged. [Policy and verification](docs/NARRATOR-POLICY.md).

**Latest optical proof:** new 49.4-second system-generated camera-iris video reached Studio card 59. Media checks passed, but final-line motion wording has an inspection warning; it is not an unconditional quality pass. The future-script guard is fixed; no duplicate or replacement will be made. See [scope, checks and limits](docs/OPTICAL-IRIS.md).

**Optical iris expansion (November 19):** reusable whole-camera, internal pivoted blades/control ring, illustrative light transmission and sensor exposure are implemented. Local geometry and visibility checks pass. Cloud generation and exact video inspection are pending; no new finished video is claimed. Permanent no-repeat protection remains enforced. See [component scope and evidence](docs/OPTICAL-IRIS.md).

**Current production rule:** create only a new idea with an unused visual setup. Previously created, reserved, scheduled, published, skipped or deleted videos stay in permanent history. Renaming, changing format, compiling shorts or rendering a corrected copy does not qualify. If no unused supported visuals remain, hold generation. See [the permanent originality policy](docs/PERMANENT-ORIGINALITY.md).

## Latest verified state — November 18

- The independent GitHub CPU voice fallback produced the 52.536-second short **Why a Check Valve Prevents Backflow**, automatically delivered to open Studio review card 55. Encoded audio passed (-16.95 LUFS, -3.07 dB true peak, 1.41% ASR word error). No human listening or final creative approval is claimed.
- Inspection found horizontal/vertical narration mismatch, a steady-flow overclaim and cropped context. Warnings are attached to the card; no approval or replacement render was invented. Future daily scripts now reject the observed direction and discharge errors; cloud verification 44349043093 passed.
- The corrected rack-and-pinion full video was a repeat-subject test, not a new-topic demonstration. The owner skipped card 54. Preserve that decision and do not automatically reopen or publish it. It did not meet the whole-object/interior-reveal storytelling standard.
- Owner direction is to judge the existing short before deciding the next video. No additional full render has been launched from that feedback.
- Automatic approval remains OFF; publishing uses owner-approved Saved items only. Daily schedules are attempts, not guarantees of completed videos. Arbitrary-topic animation and universal unattended recovery are not proven.
- ShelfMade's story outage is tracked separately in its repository. Diagnostic retention and transient-aware handling passed dedicated cloud checks; successful story recovery is still unverified.


The fourth system is How It Ticks. Repository and workflow names retain `content-engine`. It generates explainers using a limited tested animation library on GitHub Actions, with no laptop production. Unsupported topics are held. Completed videos go to Studio; only owner-approved Saved videos are eligible for enabled publishing. Historical entries below describe earlier configurations; the latest verified state above takes precedence.

- Machines come from the machine foundry (`.github/workflows/machine-foundry.yml`, once a day at 04:23 UTC, target 6 ready machines; the heartbeat also starts it when stock runs low). Builds only use stocked machines; with none ready a build stops cleanly as "waiting for the machine foundry" instead of failing and retrying. A build that fails before making a video gives its machine back (`novelty.wasted`). Current status and plan: [docs/SYSTEM-STATUS.md](docs/SYSTEM-STATUS.md).
- Runs by itself twice a day (`.github/workflows/how-it-ticks-factory.yml`, 04:05 and 09:05 UTC). Start by hand: push `publish/run.trigger` (first line `auto` or a topic).
- Each video is saved in its own release (tag `ce-YYYYMMDD-HHMM`); the list is `data/scenes/videos.json`. A `scene-review` issue is opened and shown in the owner's phone app Review tab, plus one ntfy ping.
- `scene_lib/ideas.py` thinks of a new topic and never repeats (`data/scenes/history.json`). `scene_lib/writer.py` plans and writes the scene, `scene_lib/validate.py` checks it, `scene_lib/scene.html` draws it, `scene_lib/assemble.py` adds voice, sound and music.
- Secrets (names only): GROQ_API_KEY, GEMINI_API_KEY (optional: OPENROUTER_API_KEY, CEREBRAS_API_KEY, MISTRAL_API_KEY), NTFY_TOPIC.
- Moved from zerenaod-ux/shelfmade-dashboard on 2026-11-13 so it has its own free writer allowance. Full handover guide: the private notes repo, START-HERE.md.

## TO CONNECT IT TO YOUTUBE, TIKTOK AND INSTAGRAM (owner steps, in order)
Nothing posts until all 5 steps are done AND the owner says "turn on posting". Do them on a phone or computer, signed out of the other channels' accounts.
1. **New Gmail for this channel**: https://accounts.google.com/signup . Write the address and password in your own password manager (never in GitHub or chat).
2. **YouTube channel** (signed in with the new Gmail): https://www.youtube.com/create_channel . Then https://www.youtube.com/verify (phone verify, needed to upload videos longer than 15 min and custom thumbnails).
3. **TikTok account**: https://www.tiktok.com/signup (choose "Use phone or email" > email > the new Gmail). **Instagram account**: https://www.instagram.com/accounts/emailsignup/ with the new Gmail, then in the app: Settings > Account type and tools > Switch to professional account > Creator.
4. **Free Buffer account** with the new Gmail: https://buffer.com/signup . Then https://publish.buffer.com/channels/connect : connect the TikTok and the Instagram account. In Buffer go to https://publish.buffer.com/settings/api and create an access token; add it in GitHub as the secret `BUFFER_TOKEN` here: https://github.com/zerenaod-ux/content-engine/settings/secrets/actions/new
5. **YouTube permission (one sign-in)**: tell the AI "step 5". It prepares the sign-in link; you open it, sign in with the new Gmail, tap Allow. The AI stores the result as a GitHub secret. Nothing else is needed from you.

What already exists in the other repo and gets copied here after step 5: review cards (Approve/Skip in the phone app), autopilot (checks OK -> approved by itself), the Buffer publisher, the YouTube uploader, phone alerts. Owner advice 2026-11-13: watch one week of videos before turning posting on.

## Picture rules
See PICTURE-RULES.md (owner feedback: pictures must look like the real thing).

## 2026-11-13 — implementation progress (append-only handover)

Evidence inspected: current Content Engine source and workflow at `da2c1f998f81152c17d6844d9dd06477907e16ff`, generation, rendering and review-card path. The preceding review of release `ce-20261113-2105` and its scene JSON/frames found a technically valid video with a narration/visual mismatch: narration promised separated colours while the drawing largely showed a single white line. Its explanation incorrectly suggested beams curl into the rainbow arch; observer geometry and multiple droplets matter. This is not an accurate example to publish. No audio listening or audience testing has been performed.

Edits currently written on the implementation branch (not yet validated as a complete pipeline): variable beat timings within the intended 45–65 seconds; natural narration without compulsory questions/exclamations; per-beat demonstration descriptions and numeric part-change contracts; sampled actual/part-removed rendered visibility checks with explicit limits; accepted plan/scene caching; per-line narration caching; bounded free-service request accounting; preserved last rejected stage/errors; failed ideas no longer permanently ban a subject. Blind post-plan narration rewriting has been removed because it could invalidate the demonstration mapping. Python compilation passed; regression tests and sample verification are still pending.

Remaining work and expected evidence: test claim-to-demonstration mapping and schema failures, timing, cache invalidation/reuse, free-call limits and failure memory; consolidate documentation and creative constraints; render a revised rainbow and substantially different topics. Distinguish deterministic hand-authored fixtures, fresh AI output, actual video renders and human judgment. Numeric/visibility checks cannot establish scientific correctness or viewer understanding. Measure calls and elapsed time per accepted result where live credentials permit; report missing evidence plainly.

Deployment: implementation and samples are in progress. No merge or production rollout. Content Engine posting remains OFF; ShelfMade, MindLore and AnimationDoodles are unchanged. Free quotas are finite; unlimited output and perfect quality are not guaranteed. Preserve existing README text and append further dated measured outcomes instead of replacing this entry.


## 2026-11-13 — first bounded live attempt and repair evidence (append-only)

The branch-only sample run `43523107112`, at commit `59f5b91`, ran eight passing regression tests, then freshly wrote a rainbow scene using configured free services. It used 16 measured HTTP requests: 7 responses, 9 failures, 116.069 seconds summed network time. Planning needed two candidate answers and staging three. Writing took about 116 seconds; drawing/checking took about 43 seconds. The automatic render was REJECTED because the final rainbow contributed zero visible pixels in the sampled composition. No narrated MP4 was assembled by that failed workflow. Its saved JSON and evidence remain in the `sample-0` workflow artifact. A 49.6-second silent local reconstruction was made solely for inspection; it is not an accepted video. Toaster was cancelled while writing, and plant was cancelled before execution, when the owner asked to review rainbow first. No claim of successful general automatic generation or calls per accepted video is supported by this run.

The visible failure also confirmed a deeper mismatch: the promised spectrum was represented by one red line. The estimated camera box treated an arbitrary SVG path as a small shape centred at its origin even though the actual path was elsewhere. Subsequent local edits measure SVG geometry in the browser and frame focus plus evidence together; contrasts can require separately identified parts with distinct colours/paths. Renderer, validator and numeric contracts now use the same smooth interpolation. Creative guidance was shortened, and quotas for decorative motion and compulsory sounds were removed. Ten local regression tests pass, including missing/identical spectrum members and off-origin SVG bounds. These later edits have not yet had a new cloud automatic-generation trial.

A separate hand-authored rainbow repair fixture now depicts entry refraction, three traced colour paths, internal reflection, exiting rays, sun/observer/drop arrangement and a front-view arc. Its reference is https://www.weather.gov/fgz/Rainbow . The spherical-drop ray construction uses illustrative indices 1.331, 1.337 and 1.343, yielding approximately 42.37°, 41.50° and 40.64° from the antisolar axis. This is a simplified diagram, not a realistic atmospheric simulation. Full local frame rendering and declared-part visibility checks pass; sampled frames were visually inspected. Eight narration lines were synthesized with the unchanged Andrew voice, +16% rate and +2Hz pitch; measured line durations fit their windows without speed correction. No direct audio listening or audience testing has been performed. This authored repair is a regression sample, not proof that the automatic writer now succeeds.

Further local work includes cloud cache restore/save and failure artifacts, plus a finished-result cache helper. That cache helper still needs targeted verification before rollout. A general bounded repair loop and several fresh different-topic automatic results remain outstanding. No PR has been merged, no production rollout, no publishing enabled, and the other three systems remain unchanged. Preserve earlier README content verbatim; continue appending dated results and include this requirement in the eventual PR review.

## 2026-11-13 — repaired review video and bounded repair path (append-only)

A local 55-second, 720×1280 H.264/AAC repaired rainbow review video now exists. The assembly log reports eight cached narration lines and zero synthesized lines on rebuild. The original rejected sample, full reconstructed silent preview and repaired review video are retained separately. This is authored repair evidence; it is not an automatic generation success. Direct listening has still not been performed.

Eleven local regression tests pass. New coverage verifies that a repair patch preserves untouched parts and timing, and rejects changes to timing or nonexistent replacement ids. A general automatic repair module now accepts a saved scene, observed problems and optional supplied factual context, makes bounded patch attempts, then rerenders/checks rather than repeating idea/plan stages. The build helper allows one rendered repair cycle and retains rejected JSON. Request budgets span processes through the run ledger; usage tokens are collected where providers supply them. Successful observed drawing techniques and failed causes are retained for relevant future planning, without treating them as verified facts. Cloud verification of the new automatic patch path and additional topics is pending. No rollout or posting has occurred.

## 2026-11-13 — automatic repair attempt 2 (append-only)

Branch run `43526921451` attempted two automatic patches of the saved rejected rainbow without idea/plan calls. It failed structural checks before rendering: the first patch had overlong narration and an undersized focus in a wide diagram; the second corrected narration but retained the focus issue. Consequently the different-topic jobs were skipped, and no automatic repaired video was produced. The saved attempt artifact contains the last patch/errors and request ledger; an identified retention defect omitted its complete intermediate candidate. The code now saves each full candidate with its patch/errors. The repair prompt states the existing narration window limits, and auto-camera may select a legible declared evidence path rather than a tiny object at its endpoint, without changing the narrated claim. Thirteen local tests pass, including partial narration failure recovery (completed lines reused), result reuse with zero render/network calls, and rejection of corrupted cached output. Another live repair verification is still needed; no production readiness is claimed.

## 2026-11-13 — retained automatic candidate exposed a second drawing defect (append-only)

Run `43527458395` made two patch attempts: 7 HTTP requests, 4 responses, 3 failures, 14.707 seconds network time, and 11,627 reported tokens. It stopped before rendering because an old first-step object-type rule conflicted with the new evidence-focus selection. That restriction now remains only for legacy scenes; explicit-contract scenes can focus on the physical phenomenon being demonstrated. The retained automatic candidate was then rendered locally with no new model calls. Its spectrum now uses separate parts, but its seven arc paths share identical geometry: the later paths cover earlier colours. The visibility checker correctly rejected the hidden red arc. No automatic repaired video is accepted yet. Render feedback now identifies coincident geometry as a likely occlusion cause so a repair can change the relevant drawing rather than regenerate unrelated work. Fifteen local regression tests pass. The next bounded repair will resume this saved candidate, not start over. Different-topic verification is independent so one difficult scene does not consume the whole validation sequence.

## 2026-11-13 — animation compilation and local verification (append-only)

Run `43527972664` produced no accepted automatic video. Rainbow repair stopped in a cache test because its relative reference path leaked into the test's temporary directory; the test is now isolated from that environment and passes with the workflow's reference-path settings. Toaster planning passed, but staging repeatedly declared changes while leaving the corresponding drawing fields static (16 HTTP requests; 6 responses, 10 failures; 32.269 network seconds; 31,324 reported tokens). Plant required three plan answers; staging then omitted evidence or mismatched its declared animations and used an oversized plain seed ellipse. Failure artifacts were retained.

The animation declarations now compile directly into renderer keyframes for supported numeric fields. This removes duplicate specifications that the model repeatedly failed to keep synchronized; it does not establish that the declared motion explains the narration. Conflicting declarations and unsupported part/field combinations still fail. Proposed beat durations are fitted arithmetically to the owner's 45–65-second window while preserving their pacing ratios, instead of asking a model to repair addition. The existing two-helper-label limit is enforced during rendering rather than spending regeneration calls on excess labels. Eighteen local tests pass, including real keyframe compilation, conflicting declarations, duration fitting, request-ledger persistence/time limits, and cache recovery. Live verification of these latest changes remains pending. No accepted automatic-video efficiency claim is supported yet.

## 2026-11-13 — local sample results and remaining quality barrier (append-only)

The last live batch, run `43528901592`, produced no accepted automatic video. Rainbow's two saved patches used 7 requests (4 responses, 3 failures), 7.487 network seconds and 15,270 reported tokens; the remaining structural complaint was requiring a separate numeric animation declaration for every static contrast member. Static comparisons are now inspected directly for visibility, so static parts need no invented motion. The saved automatic candidate then passed full local rendering and all numeric/visibility checks, with no new model calls. Human inspection nevertheless REJECTED it: source/observer/exit geometry is misleading, the arc appears below the ground, and the internal mechanism is not explained clearly. This is direct evidence that machine visibility checks are insufficient for editorial acceptance, not proof of automatic quality.

The two different-topic attempts also failed before rendering. Toaster encountered HTTP 429 and Gemini HTTP 503, then exhausted its bounded request allowance. Plant failed plan geometry constraints. No more live model requests were started in this batch. Rate-limit responses now retain status/Retry-After and suppress further calls to that provider while limited (or for the remaining run if no reset is supplied), preserving requests for other available providers. Plan cast/causal-link counts no longer force filler, static plan-box overlap is deferred to the timed scene checks, and reversed box bounds are normalized arithmetically. The minimum scene size is now two parts (background plus subject), allowing a detailed prop to carry a simple demonstration.

Full local silent render checks also passed for the existing hand-authored dam and bee fixtures. These are legacy compatibility checks, not fresh automatic-generation results or new editorial approvals. The authored 55-second narrated rainbow remains the stronger review sample. Twenty-one local regression tests pass. Accepted planning cache invalidation is now separate from renderer changes; failed-history updates do not throw away an already accepted plan. Diagnostic releases are proposed as unique per-run releases instead of deleting the previous generic diagnostic release, preserving existing artifacts. No merge, schedule change, publishing or edits to the other three systems occurred.

## 2026-11-13 — measured cache reuse (append-only)

A complete local build of the authored rainbow, starting with its eight accepted narration assets, took 23.174 seconds wall time and made zero model requests; all rendering/checking/assembly stages completed. The immediate checked-result cache rebuild took 0.091 seconds wall time, reused the saved MP4/report/resolved scene, and performed no rendering or narration. These numbers measure reuse of this exact authored result on this machine, not fresh automatic-video throughput or editorial acceptance. The offline ledger's total-run clock was initially zero when no model stage ran; that initialization is fixed, and the external wall measurements above are the evidence used. The latest implementation is also subject to credential-free PR regression checks; no more live-generation jobs are triggered by this documentation/code push.


## 2026-11-13 — review package and cloud test result (append-only)

Reviewable draft PR: https://github.com/zerenaod-ux/content-engine/pull/7 . Review videos and supporting files: https://github.com/zerenaod-ux/content-engine/releases/tag/ce-review-20261114-000628 . All 21 regression tests, Python compilation and renderer JavaScript syntax passed in credential-free cloud run `43531835923` at source `bb2925980cd04829d2253e8c89cd5e1411f3bdb8`. The package labels the authored narrated repair, rejected automatic silent render and legacy silent compatibility renders separately. It includes cache measurements, scene JSON, a factual rejection note, image contact sheets and file hashes. The overall reliable automatic-quality objective remains incomplete; this is a draft for inspection, not a production rollout. Posting remains OFF and the other systems are unchanged.

## 2026-11-13 — merged and speaker style (append-only)
- PR #7 merged into main by the owner's approval after she reviewed the 55-second repaired rainbow video ("it's perfect"). The other review videos were silent checks, not finished videos.
- New speaker style rule in the writer (owner's choice, based on a viral how-to Short she shared): talk straight to the viewer, one concrete action per sentence in clear order, small physical details, say why it works, calm confident tone, reassuring payoff. Only the style is used, never the other video's words.
- Not yet done: measuring the voice of the YouTube example (https://www.youtube.com/shorts/Dse32ddr_Js). YouTube cannot be reached from the AI's workspace; the owner can upload the video file to measure pace, pauses and loudness.

## 2026-11-13 — voice measured from the owner's example (append-only)
Owner uploaded a 38 s screen recording of the viral Short she likes. Measured with code (music underneath, so numbers are approximate): about 3.5 syllable beats per second, almost no pauses inside speech (a continuous flow), pitch around 154 Hz moving between about 102 and 229 Hz (lively, expressive). Our microwave narrator measured the same way: 2.8 beats per second, pitch around 93 Hz, range about 90-150 Hz (slower, lower, flatter). Change made: narrator speed +16% -> +30% and pitch +2 Hz -> +8 Hz (free edge-tts voice; the voice itself cannot be copied, only speed/pitch/style). Owner judges by ear.


## 2026-11-13 — Content Engine review folders (append-only)

Requested phone review behavior: Approve files a video under Saved, ready for a future publishing integration; Skip files it under Delete as a holding folder for possible later deletion. Neither action publishes or deletes a video. The app uses the same two-tap Approve/Skip layout as the other three systems, but its decisions are handled only in this Content Engine repository.

New folder records live under `data/scenes/review/saved/` and `data/scenes/review/delete/`; `data/scenes/review/index.json` records current membership. Each record references the existing stored video so large media files are not duplicated. Original releases and prior decision records are preserved. A review card closes only after its folder record has been committed successfully. Failed saves leave it open for retry. Reclassification retains the previous records. The existing phone key needs Issues write for this repository; no new publishing permission or account connection is introduced.

Implementation is on the review-folders branch pending review/deployment. Six local behavioral tests pass, including save-before-close, failed-push recovery, idempotency and preservation of original files. No existing video was approved or skipped as a test, and no publishing/deletion job was added.


## 2026-11-13 — Approve/Skip folders deployed (append-only)

Owner authorized deployment. The Content Engine folder handler and matching phone controls are merged and live. Backend setup completed successfully; the shared app Pages deployment completed successfully. Live read-only verification confirmed Content Engine Approve/Skip cards and working Saved/Delete views. Approve retains the video under Saved for future publishing; Skip retains it under Delete for possible later deletion. Neither action publishes or deletes media. No existing video was approved/skipped during verification. The 27 backend tests and mocked phone-browser flow passed in GitHub before deployment. Existing channel decision code is unchanged. Reopen or refresh the phone app to load the updated shell.


## STATUS 2026-11-15 (How It Ticks)
- **Accounts created:** Gmail (howitticks.channel), YouTube channel "How It Ticks", TikTok howitticks.official, Instagram howitticks.co. No passwords or keys are stored here.
- **Done:** topic picked by the system, script, AI pictures checked by vision AI, real motion on a free Kaggle GPU (LTX-Video), smooth crossfade cuts, quiet sounds, review cards in the phone app (4th channel tile).
- **Left:** (1) sharper, brighter moving clips (blur in motion), (2) owner approves the look, (3) separate GPU source (second Kaggle account waits on phone verification; Colab or Hugging Face are alternatives), (4) free Buffer account + BUFFER_TOKEN secret, (5) YouTube one-time sign-in, (6) turn the schedule back on, then auto-publish.
- **Blocked on owner:** Kaggle second-account phone code; Buffer sign-up; approval of the look.
- Schedule stays PAUSED until the owner approves the look.


## 2026-11-16 — automatic animation studio proof branch (append-only)

Owner accepted the authored drawbridge as a quality reference and requested automatic topic-to-video production without manual scene repair. A separate studio-automatic-proof branch adds a general data-only scene planner/renderer, persistent rigid object hierarchies, actual-geometry camera framing, rendered evidence and fixed-camera motion checks, measured cached narration, bounded automatic repairs and retained provenance. Eight local engineering tests pass. A branch-only cloud proof workflow will generate bridge, solar and pump topics from fresh model responses; no authored topic fixture is used. Fresh generated-video quality remains unproven until its actual outputs are inspected. Existing production workflow, paused schedule, publishing and other systems are unchanged. The authored demonstration does not count as an automatic success. Preserve this README history.


## 2026-11-16 — first fresh studio trials rejected (append-only)

Branch run 43966869289 at c756a69 produced no qualifying automatic video. Bridge exceeded the object-count limit and subsequent repairs hit provider limits/empty fallback responses. Solar had an oversized mesh group, an unsupported vector offset, insufficient words and duration; repairs failed at providers. Pump reached rendering after an automatic second candidate, but required mechanism parts were invisible and several beats had no visible action. Those candidates and service ledgers are preserved in workflow artifacts; none was manually edited or promoted.

The experimental path now waits for a known short provider reset, avoids the observed empty GitHub Models fallback, normalizes unambiguous vector offsets and total duration arithmetically, retains a global mesh budget while allowing larger object groups, and asks a model to critique claims/physical geometry before rendering. Model critique is not external fact verification. Ten local engineering tests pass. A second bounded trial remains necessary; no general automatic-quality success or production rollout is claimed.

## 2026-11-16 — complete automatic-studio handover and current blockers (append-only)

Two cloud batches (43966869289 and 43967854149) have finished: all six topic trials were rejected and no qualifying automatic video was produced. Invalid scene design, invisible/static mechanism parts, malformed timing keys, and free-provider request/token/payload failures are the recorded blockers. The authored drawbridge remains a manually built reference, not automatic proof. Ten local engineering tests pass; production schedule remains paused and Studio has no progress integration for this experiment.

The latest source compacts critique requests, reuses unchanged valid candidates when critique services fail, retains sanitized service-error details, and adds the existing Gemini Flash family as a cloud fallback. These latest changes still need a fresh cloud trial. Full state, evidence links, remaining work and limitations are in studio_lib/STATUS.md. Demo source, tests, code and handover are saved on the draft branch; no production merge, publishing, deletion or new monitor is enabled. No pending user input is needed. Trial runs now require an explicit trigger so documentation saves do not spend model quota.

## 2026-11-16 — continued automatic proof (append-only)

Owner asked to continue. Explicit third trial 43973200928 is running at source 26513de43f485919ccd2632a3992e053c4678912, testing compact critiques, unchanged-candidate retry and Gemini Flash fallback. No automatic video is yet accepted. Subsequent code refinement samples within each beat, preventing a returning mechanism from being mistaken for a still picture. Eleven local tests pass; the new motion-check refinement was written after that trial started and is not yet cloud-verified. The correct next validation is one repeatable automatic mechanism before broader coverage. No input from the owner is pending, and Studio/production remain unchanged.

## 2026-11-16 — tested-component architecture after nine rejected trials (append-only)

The third raw-geometry batch 43973200928 is complete: bridge, solar and pump all failed. Nine topic trials across three batches produced no qualifying automatic video. Solar critique caught invented mechanical behavior in a photovoltaic explanation, showing a substantive planning failure beyond quotas. Provider limits/unavailable models also prevented repairs; one free provider reported its daily allowance exhausted. No paid credits were purchased.

The replacement pilot restricts the model to supported mechanism selection, fresh narration, hook and bounded camera preferences. A procedural bascule bridge component owns geometry, rigid coupling, gears, safety action order, continuous roadway and the full water setting; it reuses reviewed engine code, not a generated scene edited by hand. This first component supports bascule bridges only; arbitrary-topic support is explicitly false. It saves integrity-checked automatic director plans, measured narration and hashed rendered video for reuse after interruption. Unavailable models are skipped and Gemini catalog prefixes normalized. The pilot workflow tests a fresh run, then a zero-model-credential reuse run. Nineteen local engineering tests pass. Cloud execution and owner judgment of a newly generated component video remain pending. This is not a proven permanent fix or production rollout. Existing main workflow, paused schedule, publishing and Studio remain unchanged.

## 2026-11-16 — first component result and three-mechanism library (append-only)

The first tested-component pilot completed successfully on GitHub: run 43975740383 at 2b5bb03e7c7c798b6babfd756062bb4ffd03344b produced a 48.028-second bridge video in 161.815 seconds total. Its model ledger recorded four HTTP requests, four responses, zero failures, 8.137 seconds service time and 5,470 reported tokens. The same generated plan/narration/render was reused with no model credentials in 3.421 seconds. This is a limited component-pipeline result, not arbitrary-topic proof or editorial acceptance. Inspection found spoken camera instructions and a claim that bridge motion began during a static pivot beat; these defects were reported to the owner. The original result was shown unchanged and retained. The system contract now prohibits production/camera narration and binds the pivot beat to its static state; no generated plan was manually edited.

At the owner's request, the procedural library now also contains a photovoltaic cell/panel with a closed DC circuit and load, and a single-acting piston pump with coupled chamber volume and check valves. A registry gives each component its factual/action contract and primary reference. The automatic director selects the supported mechanism from a topic and generates narration/hook/bounded camera preferences; it rejects unsupported topics. Solar cell behavior is an explicitly enlarged illustrative cutaway; the lamp is a DC load, not an inverter model. The pump is not a full fluid simulation. Twenty-five local tests pass, including valve exclusivity, intake/delivery volume direction, load timing and rendered evidence visibility. Local preview sheets were inspected and framing was enlarged before cloud trials.

A new explicit three-topic proof workflow will test bridge, solar and pump and a credential-free reuse for each. Those new library videos have not yet been produced or editorially accepted. Production, paused schedule, review decisions and publishing remain unchanged. Resumable checkpoints survive reruns; no overnight retry scheduler has been enabled.

## 2026-11-16 — solar automatic result and targeted provider repair (append-only)

Three-mechanism run 43978789117 at 5498117df70bb091ddafae6c76f9a1c5d754454d selected the photovoltaic component and completed a 48.062-second solar video in 123.633 seconds; saved-stage reuse without model credentials took 2.077 seconds. This is a technical result pending visual/narration review, not owner approval. Pump is still running at this entry. Bridge's revised run retained its generated director plan but stopped when the provider refused JSON validation and fallbacks were unavailable/limited.

The provider adapter now makes one bounded plain-response retry for the observed JSON-mode refusal, uses documented low reasoning effort for GPT-OSS, and gives the compact narration critique sufficient response room. Twenty-six local tests pass, including the exact observed JSON-refusal recovery. A targeted bridge retry restores the existing library checkpoints instead of discarding valid generated work. No generated scene/plan is hand-edited. Production and Studio remain unchanged.

## 2026-11-16 — targeted pump recovery (append-only)

The three-topic batch completed: solar technically succeeded and passed credential-free cached reuse; bridge and pump stopped at the same provider JSON-mode refusal followed by unavailable/limited fallbacks. Their valid generated plans remain checkpointed. The bridge recovery run 43979521549 is active with the bounded provider fix. The single-component proof workflow now accepts an explicit supported topic; its next queued run resumes the pump checkpoint using that same fix. The solar output is retained for review. No generated plans are manually edited and no production behavior changes.

## 2026-11-16 — three component outputs, editorial corrections and review adapter (append-only)

All three supported mechanisms have now produced automatic cloud videos using engine-owned geometry/action order and model-written plans/narration, without manual generated-plan edits. Solar run 43978789117: 48.062 s output, 123.633 s build, 2.077 s cached reuse. Bridge recovery 43979521549: 48 s output, 153.438 s resumed build, 2.920 s cached reuse. Pump recovery 43979740298: 48 s output, 77.257 s resumed build, 1.945 s cached reuse. These are technical results, not editorial approvals or arbitrary-topic proof. Original artifacts and plans are preserved. Solar was shown to the owner unchanged.

Inspection found remaining spoken/visual mismatches: solar claimed visible wiring was absent; the bridge announced a static close-up; the pump described a filling reservoir whose level was fixed. The system now rejects camera/close-up production narration and false wiring-absence claims, enforces a How/Why title, and couples source/receiver levels to intake/delivery with a normalized volume balance. This is an illustrative hydraulic diagram, not a calibrated fluid simulation. Checkpoints now use per-component contract versions and migrate valid prior plans, avoiding unrelated cache invalidation. No generated plan/video is manually patched. Thirty-one local tests pass, including release/review adapter behavior and preserving existing outputs. A fresh three-topic proof of this exact source remains necessary.

The draft production adapter uses the existing release, videos index and Studio review-card path and emits checks-warn for owner review, never automatic approval. The draft scene-factory workflow uses CPU component generation and removes unused generative GPU/browser dependencies; its schedule remains commented/paused. Main is NOT merged/deployed. No existing Studio cards, review decisions, accounts, platform publishing or other systems are changed. New app progress UI and automatic overnight retries are not implemented. Unsupported topics fail explicitly rather than receiving unrelated footage.


## 2026-11-17 — live status and cinematic comparison (append-only)

The tested-component system is now deployed for bridge, solar, piston pump and wind topics. Seven new-style shorts and one long compilation were identified. Daily short generation is enabled. Automatic approval was explicitly turned OFF and verified; publishing remains ON for approved/Saved items. The latest inspected publisher run scheduled nothing; no successful YouTube publication today was established from the system's records.

The latest long video plays, but its workflow hid a rebase/index-save failure behind a successful job status. Its release and Review card exist while the main index omits it. This remains unfixed. New comparison work is separate: five implemented code areas (story, Blender visuals, camera, speech timing, captions/sound), with three caption tests passing and the first automatic cloud render still in progress. None of the six upgrade items is yet verified in a finished upgraded video. No hand-edited script/video or production rollout is claimed. Full current evidence, six-item checklist, limitations and remaining work: [docs/SYSTEM-STATUS.md](docs/SYSTEM-STATUS.md). Earlier dated histories are preserved.


## 2026-11-17 — corrected hand-generator comparison delivered (append-only)

The system generated a fresh topic, “How a hand-cranked generator turns effort into light,” without manual generated-script or video edits. Earlier output 44066025188 passed audio tests but was rejected on inspection for stationary-core/cover narration errors; its Studio card is explicitly marked as needing correction. A subsequent script-only attempt 44068378801 was rejected before rendering. The writer now preserves valid lines during bounded repairs, allows stationary supporting bearings, and rejects offset-shaft, stationary-core torque, cover-direction, lamp-closes-circuit and pre-switch current claims.

Final cloud run 44068968307 completed successfully and produced 38.376 seconds in 579.878 seconds (about 9.7 minutes for the build). Script, encoded-frame samples across the sequence, caption intervals and independent audio transcript were inspected. The corrected explanation describes induced voltage with the switch open, then current through the lamp after closure. Forty-one caption groups have zero overlaps and do not cross beat boundaries. Speech is modestly faster (+26/+32 percent TTS settings, about 183 words/minute overall); coupled rotor/crank motion is about 15 percent faster than the previous cinematic version.

Encoded audio: -16.28 LUFS integrated loudness, -1.23 dB true peak, 2.56 percent independent ASR word error rate; full media decode passed. This is automated audio verification and transcript review, NOT a claim of human listening or subjective aesthetic approval. Eleven local tests pass. The cloud run passed its applicable tests and audio gate.

Delivery run 44070603413 succeeded. Studio card: https://github.com/zerenaod-ux/content-engine/issues/45 . Title: “How Turning a Handle Lights a Lamp 💡”. Its index entry exists and the immutable mobile MP4 returned HTTP 200 with video/mp4 and byte-range support. Original and rejected samples remain separate. Automatic approval is verified OFF. No approval or publishing action was taken. The cinematic renderer remains a tested comparison workflow on its branch, not the daily production default; owner review is still required before a broad rollout. The older long-video index defect remains separate and unresolved.


## November 17 — confirmed output, Studio delivery and publishing read-back

Corrected hydraulic diagram run completed from the topic using its saved accepted model-written script and eight cached voice lines: 38.672 seconds, 288.75 seconds build time, zero new voice requests and no manual generated-script/video edits. Playback decode, caption checks and automated audio checks passed (-16.44 LUFS, -1.3 dB true peak, 0% ASR word error, about 185 words/minute). Sampled encoded frames confirm the unrelated circuit disclosure is removed and label contrast improved. Direct human listening was NOT performed. Owner aesthetic/scientific approval is still required; this is a simplified hydraulic schematic, not a photorealistic device or proof for arbitrary topics.

Studio delivery succeeded. Indexed card: “Why Hydraulic Lifts Trade Travel 🏗️”, issue 46, source run 44136986640. Immutable mobile MP4 saved and review card open; no approval/publishing decision made for the hydraulic sample. Only the corrected sample was delivered; the earlier failed-delivery artifact is retained as evidence.

Recovered the owner's existing approval for “Why Direct-Drive Needs No Gearbox”: review tag parsing now accepts the precise cinematic suffix, the video is in Saved, and its card is closed. Initial publishing queued Instagram/TikTok but YouTube refused to read the video URL. Added a bounded retry only for explicit media-fetch rejection, never retrying ambiguous creation failures/successes; unsuccessful handoffs now fail visibly while retaining successful per-platform state. Retrying scheduled only YouTube. Read-only Buffer verification confirmed one scheduled copy per platform: YouTube November 17 at 12:30 PM Chicago, TikTok at 6 PM, Instagram at 7 PM. These are scheduled, NOT confirmed live publications.

Owner clarified the ongoing target: three new generation attempts daily and two approved videos published daily per platform. Configuration has three creation slots and two per-platform publishing slots. Actual sustained daily output is not yet proven and requires sufficient approved videos/provider capacity. Newest unscheduled approvals now fill future slots first; already scheduled or published records are kept and not duplicated. Automatic approval remains off. The new six diagram prototypes remain in the cinematic test branch; daily production still uses its existing supported-component renderer. There is no guarantee of every possible topic or perfect semantic duplicate detection.

Known separate issues: two legacy review cards have no valid indexed video, so review reconciliation can still report those failures even though the approved wind card was filed correctly. The older long-video indexing defect remains outside this change. No assets or owner decisions were deleted or reset.


## November 17 — current production contract and full-video redesign

Owner requires system-selected unique topics, meaningful multi-stage causal motion, shorts of 40–70 seconds, and a separate original 2–5-minute native-widescreen single-topic pipeline. Current ce_long.py concatenates shorts with side panels; two existing full-video releases repeat the same compilation title. This legacy pipeline does NOT meet the new requirement and has not yet been replaced. See [the current production planner](docs/PRODUCTION-PLANNER.md) for acceptance criteria and verified versus unfinished work. Automatic topic proof is running; no new-topic success is claimed yet. The 42.104-second lever recovery reached Studio with passing automated audio but is labeled not a richer-motion quality pass. Earlier entries are retained as historical evidence.


## November 17 — recovery and quality handover saved

Production recovery passed a live no-media test: an intentionally failed first attempt resumed automatically and passed the second attempt. Studio's shared phone/laptop Status page now shows tracked production stages and recovery holds. The system-selected hydraulic short rendered and reached Studio, but inspection rejected it as a novelty proof because the plural coverage check missed an older Hydraulic Lifts title. Its card is clearly marked; no owner decision was changed. The original full path is implemented on the test branch but has no finished inspected output yet. It stopped on narration length and an unshown geometry-comparison topic. The writer now repairs only invalid sections, selection blocks unshown comparisons, and plural coverage is corrected; fresh automatic proofs are pending. Shared provider cooldowns honor known reset information in addition to per-service leases.

See [the complete recovery and quality handover](docs/RECOVERY-AND-QUALITY-HANDOVER.md) for sources, failed attempts, deployed versus pending work and continuation steps. Local tests: 50 cinematic, 9 full-format and 8 recovery pass. No unit test is a quality approval. How It Ticks automatic approval remains off; new proofs wait for owner review.


## Latest follow-through — November 17

The previous short stopped on total narration length and the original full proof exhausted unique candidates. Implemented targeted model-only length repair and added a coupled eccentric cam/follower/spring component to full-format coverage. System-selected automatic proofs are running with these changes; no completed quality pass is claimed. Local tests: 51 cinematic, 11 full-format and 8 recovery pass. See [latest quality corrections](docs/LATEST-QUALITY-CORRECTIONS.md) for exact scope, physical assumptions and pending verification. Full video remains on the test branch, not the scheduled compilation replacement. All owner decisions and approval settings are preserved.


## Verified session update — November 17, 2026, evening Chicago

- **Thermal visual system:** reusable solid cutaway, locally vibrating particles, highlighted contact interface, directional energy markers, and explicit microscopic-illustration labels are implemented on the cinematic test branch. Energy markers stop at equilibrium while particles keep moving. Silent camera rules remain. 54 cinematic, 17 full-format and 16 recovery checks passed; Blender geometry-only check passed with 34 objects, zero images/video rendered locally.
- **Automatic result:** cloud run [thermal correction](https://github.com/zerenaod-ux/content-engine/actions/runs/44228814968) completed successfully. [Studio delivery](https://github.com/zerenaod-ux/content-engine/actions/runs/44230426260) also succeeded. This repairs the original system-selected thermal topic; it is not an additional unique-topic proof. Owner watched the result, said it was better and approved it. Review card 51 reached Saved. Owner approval is separate from automated test evidence.
- **Solar rejection:** owner rejected “How Solar Panels Turn Sunlight Into Power.” Its existing approval briefly scheduled future posts before the rejection finished filing. The video is retained in Delete. [Targeted cancellation](https://github.com/zerenaod-ux/content-engine/actions/runs/44230914712) removed its three future YouTube, Instagram and TikTok bookings and verified they were absent afterward. No video file was deleted. Cancellation is currently targeted recovery, not yet a general automatic revocation service.
- **Review UI fix, deployed:** both Approve and Skip show that the decision was received, hide repeat action buttons, poll for durable closure, and remove the closed card. Unavailable/slow status stays explicit. No mutation is repeated by polling. Eleven UI/model tests pass; shared phone and laptop layout checks pass. The deployed shell cache is version 11. Notes: [review filing](https://github.com/zerenaod-ux/shelfmade-dashboard/blob/master/docs/app/REVIEW-FILING-NOTES.md).
- **Older compilation record:** filing job failure identified card 40's missing generated-video catalog entry. Its original release and MP4 asset were verified, and the matching catalog row was restored without changing the owner's existing Skip. Filing rerun submitted; closure still requires confirmation. This remains an old stitched compilation, not the new original full-format pipeline.
- **Open work:** latest original full-video proof is still failed on script-length constraints; no original 2–5-minute full-video success is claimed. Richer thermal output does not prove arbitrary-topic support or cinematic rollout to daily production. Shared technical delivery seals do not replace semantic visual/audio review.
- **Controls:** How It Ticks automatic approval remains OFF; Saved-only publishing remains enabled. Previously configured targets are three generation slots and two publishing slots per platform per day, conditional on successful generation and owner approvals. No approval was invented or applied to other cards.


## November 18 — corrected original full video and production replacement

The original single-topic rack-and-pinion proof is now delivered as **How Pinion Rotation Reverses Rack Travel ⚙️**, Studio review card 53. [Corrected cloud run](https://github.com/zerenaod-ux/content-engine/actions/runs/44269243004) produced 145.8 seconds at 1280×720, with no manual generated-script/video edits or reused shorts. All 16 voice lines were reused from cache, with zero new voice requests; resumed build took 82.4 seconds after setup. Encoded audio passed at -16.82 LUFS/-2.94 dB true peak and about 1.05% independent ASR word error. Every chapter's sampled image and transcript was inspected; this is not a claim of human listening to the entire recording. Owner review is still required.

Inspection caught and corrected a pinion/rack sign error that prior formula-only tests missed. Independent contact-velocity and thread-phase tests now check rack and lead-screw geometry, and the input shaft has a rotating mark. The incorrect preliminary card 52 was withdrawn with quality-hold, without inventing an owner Skip or approval. Its media remains as evidence.

The main scheduled full-video workflow now uses this original-topic pipeline instead of concatenating shorts with blurred side panels. Its existing every-two-days UTC start schedule and manual trigger remain. It has original 2–5 minute narration, native landscape rendering, full-history topic checks, bounded outage recovery, evidence gates and automatic Studio delivery. Production topic selection can reuse tested components for different concepts; it still rejects duplicate topics. Full supported components are rack-and-pinion, lead screw and eccentric cam. The first scheduled run on main still needs observation. See [production scope](https://github.com/zerenaod-ux/content-engine/blob/main/docs/ORIGINAL-FULL-PRODUCTION.md).

The common audio-finishing rule is live on the daily short path and shared with cinematic/full code. The new relevant-code verification workflow runs 23 full-format, 54 cinematic, 17 recovery and 34 legacy studio checks (128 total); its main-branch outcome is tracked separately from rendered proof. Daily short visual rollout and a second voice provider remain unfinished. No claim of arbitrary-topic capability, unlimited free services or universal unattended recovery is made.

A continuing system-health heartbeat has been created in Codex every 15 minutes, alongside GitHub's cloud recovery coordinator. It is scheduled successfully; its first unattended execution has not yet been verified. Desktop/local follow-ups can depend on app/computer availability when local files are needed; this is not an unconditional cloud wake-up guarantee. Video production remains on GitHub runners. How It Ticks automatic approval stays OFF, and publishing remains owner-approved Saved only.


## Scheduled monitor: daily recovery and scope audit, November 18

The existing daily narration retry stopped at a shared topic-ledger git merge conflict; blindly repeating git pull could not fix an unresolved JSON merge. Daily reservations and generated-record deltas now use conflict-safe Contents API updates, preserve concurrent rows, deduplicate tags, and save the video index before opening its Studio card. Missing history still blocks generation. The persistence-only cloud verification passed (133 checks).

Before further media requests, inspection of the retained candidate found that its anti-reflective solar-coating topic is not shown by the existing photovoltaic component. The cached script described unrendered coating and reflected-light effects. That candidate is explicitly held with no automatic retry, rather than delivered or manually substituted. Its original reservation and script are retained. Known unsupported detail checks now run in automatic selection, explicit preparation/build and cached/generated plan validation; the system can choose another supported concept on a fresh scheduled run. This does not add the missing optical component or prove arbitrary-topic coverage.

The first cloud verification of these scope guards was cancelled during an unbounded dependency fetch, before tests. Daily/full production and code verification now reuse installed FFmpeg/fonts and bound missing-dependency fetches. The latest cloud rerun is pending at this update; all 137 local format, cinematic, recovery and studio checks pass. The supported full-video proof remains in Studio awaiting owner review; no owner decisions or publishing settings changed.


### How It Ticks explanation style

Future generated explanations use a shared [causal visual storytelling policy](docs/CAUSAL-VISUAL-STORYTELLING.md): concrete problem, supported solution, visible consequence and payoff. Wording stays original. Every narrated physical action must match the supplied visible action for that beat; camera movement alone is not mechanism evidence. The rule is connected to daily component, cinematic, original full-format and experimental scene writers. This authoring change does not claim a new rendered quality pass.

Daily How It Ticks transition timing and whole-object framing are implemented in the [spoken-action update](docs/SPOKEN-ACTION-TIMING.md). Real media verification remains pending; this is not a new video quality pass or arbitrary-topic support.


## 2026-11-19 native visual quality work (staged)
Native 1080p daily finish, three new physical assemblies, bounded missing-slot reconciliation and identity-checked retention collection are implemented locally. See [the implementation and verification record](docs/VISUAL-QUALITY-AND-DAILY-RELIABILITY.md). Cloud proof and delivery are pending; no existing video is recreated, no automatic approval is enabled, and Doodles generation is untouched.


## Cloud result — 2026-11-19, native daily quality proof
The regular system chose and reserved the unused gated-padlock family in run [44626696622](https://github.com/zerenaod-ux/content-engine/actions/runs/44626696622), generated its own script, narration and animation, and delivered the original 50.3-second 1080×1920 short to Studio card 61: **Why a Three‑Wheel Padlock Only Releases**. No generated script or frame was manually edited. Source SHA-256: `5397fb1cb8a2d3f34d8d8f2b8f302de85fb2e33031e475291e0b94f1d70408be`.

The 234 cloud checks passed before generation. Actual media fully decoded, all sealed source hashes matched, and 24 encoded frames covering all eight beats were inspected. The full object, lifted housing, sequential wheel motion, gate/fence release and raised shackle are visible. Encoded source audio: −18.02 LUFS, −3.03 dB true peak, zero independent-ASR word errors, 153 words, approximately 182.5 wpm. The fixed speaker remains Kokoro `am_fenrir`. This is automatic speech analysis, not a human listening claim.

The exact Studio CDN copy was separately downloaded and fully decoded: 1080×1920, 50.309 seconds, −18.0 LUFS, −2.9 dB true peak. Full-video SSIM against the source is 0.999572. It is a review sample, not approved or published. A timing refinement remains: the bar drop follows its spoken verb by roughly 1.5 seconds within the same narrated beat. Some non-target casing/shackle edges leave the frame during internal close-ups; all target wheels and the opening sequence remain visible. Do not describe this as exact synchronization for every word, photorealism, or a human acting/aesthetic pass. The created lock family is permanently consumed; do not rerender it.

Delivery audit found the old phone path unnecessarily re-encoded even small sources and could silently continue after copy failure. Future daily deliveries preserve a small verified H264/AAC original byte-for-byte, maintain dimensions and audio when an oversized transport copy is necessary, enforce the CDN size budget and fail visibly before writing a bad review URL. The exact original proof file passed the new delivery helper unchanged at 7,896,142 bytes; the existing Studio booking/card is preserved.

Bounded catch-up is enabled after this proof, and its immediate live read-back succeeded (zero extra dispatches; five completed outputs today; three unused visual families). Live history already contains more than three completed shorts on today's Chicago calendar day, including earlier manual proofs, so it must not dispatch extra daily work today. Three unused supported assemblies remain (relay, thermostat, clothespin); more expansion is required after they are consumed. One regular-path manual trigger is not evidence of an observed unattended three-video day.

The live audience job succeeded as an availability check but reports **connection_required**. How It Ticks has no configured identity-verified retention connection here. Connect `YT_REFRESH_TOKEN_HOWITTICKS` with `youtube.readonly` and `yt-analytics.readonly` (plus client credentials) before any retention-driven hook decisions. Buffer views remain available independently. Other channels' credentials/data are not substituted. Doodles generation and approval/publishing choices were untouched.

Final verification: [236 cloud checks passed](https://github.com/zerenaod-ux/content-engine/actions/runs/44629668745). The [cloud native-delivery proof](https://github.com/zerenaod-ux/content-engine/actions/runs/44629787836) used the actual original production MP4 and preserved its 7,896,142 bytes and SHA-256 exactly, with full decode successful. No new media was generated by that proof. Studio card 61 remains the single original review card; the timing note and retention-connection gap above remain explicit.


## 2026-11-19 timing, library and connected retention follow-up
Future-action timing now uses measured result phrases. Zipper, stapler and optical-fibre assemblies extend the unused library to six families. Real How It Ticks retention is connected through vidIQ and captured with freshness limits. An unattended-proof recorder distinguishes a completed real scheduled delivery from manual tests or quota holds; that next real run is still pending. See [implementation, evidence and remaining boundaries](docs/TIMING-LIBRARY-AND-RETENTION.md). 254 cloud checks and live status/retention read-backs passed. Existing media and owner decisions are preserved. The real unattended delivery remains pending for the next eligible intended start, November 20 at 03:05 Chicago time.

Retention preference confirmed: refresh only when requested. Saved evidence expires for writing guidance after 48 hours. No daily vidIQ credit spending or recurring Codex reminder was enabled.

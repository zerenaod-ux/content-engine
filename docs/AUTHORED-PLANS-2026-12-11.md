# How It Ticks: authored plans and hand-built machines (2026-12-11)

## Problem
- Every machine in the library had been used (0 unused pairs), so each new video needed a new machine. The machine foundry asks the free AI to write that machine's 3D code.
- The free AI also wrote each topic, script, editor pass and fact check. On Dec 10-11 the Groq daily cap (200,000 tokens) ran out; two of three overnight runs made no video.

## Change
1. **Hand-built machines.** New machines are written by hand in `studio_lib/<key>.py` + `machines/<key>.json`, the same format the foundry uses. Each must pass `tests/studio/test_machine_specs.py` (motion contract, visibility, overview framing) and `tests/studio/test_picture_check.py`.
2. **Authored plans.** `data/scenes/authored-plans.json` holds a hand-written plan per new machine (`studio_lib/authored.py`).
   - Topic choice: if an unused machine has an authored plan, the build takes it. No AI topic call.
   - Director: the authored plan must pass `validate()` (beat lengths, total words, title, hook, motion cues, story rules). No AI script, editor pass or fact check. The fact check is done by hand against the machine's fact sheet and recorded in `narration-critique.json` ("auditor": authored plan).
   - All picture, motion, voice, timing and audio checks still run. Owner review is unchanged.
3. Test: `tests/studio/test_authored_plans.py` (every authored plan passes the rules, one per machine, only unused machines are picked).

## Machines added
| Key | Machine | Topic |
|---|---|---|
| disc_music_box | Hand-cranked disc music box: crank, 12-tooth pinion, 36-tooth pinned disc, steel comb | How a hand-cranked music box plays a tune |
| gumball_machine | Glass globe over a four-pocket feed wheel; a quarter turn of the handle delivers one gumball down the chute | How a gumball machine drops exactly one gumball per turn |
| bicycle_bell | Rotary bell: thumb lever's 30-tooth gear spins an 8-tooth pinion and a rotor with two clappers; spring return rings again | How a bicycle bell rings twice from one thumb push |
| trebuchet | Counterweight trebuchet, 4-to-1 arm, sling release, winch rewind | How a trebuchet turns a falling weight into a fast throw |
| phone_dial | Telephone dial: wind to the finger stop, spring return turns a 40:10 ring gear and a three-lobe cam that opens the contacts once per step | How a telephone dial counts out each digit as clicks |
| toggle_switch | Toggle light switch: spring plunger passes over the rocker pivot and snaps the contacts; lamp circuit | Why a light switch snaps instead of stopping halfway |
| salad_spinner | Salad spinner from above: 36:12 gears spin the slotted basket; drops fly out onto the solid bowl | How a salad spinner dries leaves by spinning them |
| wing_corkscrew | Wing corkscrew: worm screws into the cork while the rack turns two geared wings up; pressing them pulls the cork | How a wing corkscrew pulls a cork with gears |
| can_opener | Side-wheel can opener from above: the cutting wheel stays put while the feed wheel walks the can round; the lid lifts at the end | How a hand can opener cuts around the lid |
| mousetrap | Spring mousetrap from the side: hold-down bar on the pedal catch, coiled spring drives the hammer over when the pedal moves | How a spring mousetrap snaps from a tiny nudge |

Note: `studio_lib/music_box.py` is an older, unregistered cylinder music box drawing (no spec). It is kept as it was; the new machine uses the key `disc_music_box`.

## Look change (owner request, Dec 11)
- Backdrops are now bright, clear studio colors (sky, mint, peach, lilac, sand) instead of dark rooms. Each machine keeps one color, picked from its name. The edge shadow (vignette) is much lighter. Code: `studio_lib/cinematic.py` THEMES.
- Speech subtitles are off. Set `CE_SPEECH_CAPTIONS=1` to bring them back. The small "Working model · simplified" label stays. Code: `studio_lib/director.py` SPEECH_CAPTIONS.

## Back-to-back builds
- Only one factory run can render at a time. After a successful build, the step "Start the next authored video" in `.github/workflows/how-it-ticks-factory.yml` starts the next run if an authored machine is still unused. The chain stops by itself when every authored machine has a video.

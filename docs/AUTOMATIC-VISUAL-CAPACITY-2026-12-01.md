# How It Ticks: automatic visual capacity expansion — 2026-12-01

## Problem

The December 1 scheduled factory reported no unused supported visuals. Its guard correctly held rather than repeat a prior visual setup. A strict machine writer already existed, but automatic topic selection never called it, and factory admission considered only the pre-registered catalog.

## Change now on main

- Factory admission recognizes when the machine writer has an unused idea to validate.
- When a scheduled or bounded recovery run exhausts existing visuals, the writer generates a new mechanism spec and runs it through its existing isolated code allow-list and sandbox.
- The visual contract is measured from state motion; listed parts must change the picture when hidden; the picture check enforces detail, color, motion, and framing before registration.
- The normal system then selects a topic from the new component's factual actions. Existing full-history repeat and reservation checks still apply.
- A validated generated component is persisted into `machines/mw_*.json` before Studio delivery. Daily retries mark themselves as automatic so they can resume the expansion path.
- The candidate bank contains 18 candidate ideas after known previously covered concepts were removed or replaced. They are candidates, not 18 proven visuals. One persisted pen visual is currently quarantined because its generated facts included an unsupported gear and its button failed the director's required-part visibility check.
- The lower-quality kit-recipe fallback remains paused.
- Automatic `auto` push runs now use the same bounded fresh-topic retry as scheduled runs. Pushes with a specifically supplied topic do not silently change it.

## Safeguards and verification

The focused visual-expansion regression passed on December 1 at 7:25 p.m. Chicago time after adding the missing `edge-tts` dependency and checking ideas against saved history. The wider shared suite passed (run 46787041894).

A real automatic proof (run 46787134980) successfully selected and persisted a generated retractable-pen component, then stopped during story planning. The scene director rejected the draft for a missing opening question, screen-focused phrasing, and beats that did not name actual visible actions. No narration, render, or Studio card was produced. The automatic recovery correctly released the failed reservation. Review also found an unsupported gear in the generated pen description.

To prevent this component from being reused prematurely, generated specs now carry a production-readiness flag and the candidate is held out of topic selection. The scene repair path now targets the exact failed beats while retaining every factual, motion, duration, and no-repeat check. A regression confirms quarantined components cannot be selected. Generated machine writing now runs the director’s required-part visibility preflight before persistence. The full Studio suite passed 223 tests (run 46795197063) and the focused visual-expansion regression passed (run 46795169476). The system-selected proof began Dec 1 at about 8:35 p.m. Chicago time (run 46796220004) and failed before topic reservation/rendering. The machine writer spent 10 attempts on one garage-door candidate, structural checks rejected its code/facts, then provider fallbacks reached rate limits. That exposed two reliability gaps: the writer retried one idea too long, and the new director preflight lacked an output directory. The fixes now create the directory, try up to three different ideas with three attempts per idea, persist structural rejections by prompt version, and keep provider outages eligible for retry. Automatic `auto` pushes now receive bounded fresh-topic recovery too. The current implementation still needs a passing cloud regression and a finished video delivered to Studio; check the latest run before relying on status.

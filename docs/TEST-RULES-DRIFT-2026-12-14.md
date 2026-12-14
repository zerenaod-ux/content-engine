# Test suite matched to the Dec 13 length rules (December 14, 2026)

## What failed

Two workflows stayed red on December 14:

- **Original How It Ticks full video** (`ce-long.yml`, scheduled run 49196383369) stops at its first step,
  `python -m unittest discover -s tests/studio`, so no full video is made.
- **Verify shared How It Ticks production rules** (`how-it-ticks-verification.yml`, run 49209689311) failed in
  `tests/cinema`.

## Why

On December 13 Naod asked for longer Shorts, so `studio_lib/short_format.py` made the new "short" profile the
default (36 to 56 seconds, 110 to 135 words). The tests still used the old numbers (25 to 45 seconds, 75 to 105
words). The production code was right; the tests were out of date. Eight tests failed for this one reason.

## Fix (tests only, no production code changed)

- `tests/cinema/test_duration.py` now reads the range from `studio_lib.duration` (which reads `short_format.SECONDS`),
  so it follows any future length change.
- `tests/studio/test_components.py`, `test_library.py`, `test_section_repair.py`, `test_production.py`,
  `tests/recovery/test_quality_gate.py` and `test_measured_pacing.py` use fixtures written for the old numbers.
  They now run under the `legacy` profile, which is still the real profile for hand-written plans from before
  December 13, and put the rules back when they finish.

## Checked

`tests/longform`, `tests/cinema`, `tests/recovery` and `tests/studio` all pass locally, and
`python -m studio_lib.novelty --audit` runs clean.

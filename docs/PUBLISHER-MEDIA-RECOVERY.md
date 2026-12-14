# Approved-media handoff — November 18

The owner approved check-valve short card 55, and filing succeeded. Publisher run 44362291376 booked TikTok but YouTube and Instagram explicitly rejected the CDN media URL. The verified GitHub Pages copy returns HTTP 200, video/mp4, byte-range support and a 12 MB payload.

The publisher now uses the same owned Pages media as an alternative only after an explicit no-post-created media rejection. It verifies the alternative media content type before retrying. Ambiguous transport failures and successful creations are never retried; existing per-platform bookings remain deduplicated by saved state. Exhausted platform failures now fail the job visibly; the existing always-run state-save step retains successful bookings first.

Three local mocked regression tests pass; dedicated cloud verification is pending. No publishing replay was started by the code commit. TikTok must not be rebooked. The approved video's inspection warnings remain recorded; no owner decision was changed.

## Verified recovery

Publisher media cloud checks 44366076529 passed after updating legacy retry tests to import the complete module. Publisher replay 44362291376 attempt 2 succeeded. Read-only verification 44366483794 confirmed exactly one scheduled check-valve post per platform: YouTube November 19 at 12:30 PM Chicago, TikTok November 19 at 6 PM, Instagram November 19 at 7 PM. TikTok's existing booking was preserved. These are scheduled, not published.

The section-length repair also passed shared cloud checks 44366400686. Actual subsequent generation remains separate verification; no new quality-approved video is claimed. The repeating fifteen-minute Codex monitor was deleted at the owner's request; GitHub generation and recovery schedules remain enabled.

## 3D first (owner, 2026-12-14)
"We're just going to post 3D. The other ones only when we are out of 3D."
`newest_waiting` in ce_publisher.py now sorts approved videos with 3D first (newest 3D first), then the older
2D videos, newest first. A video counts as 3D when its entry in data/scenes/videos.json has a topic_key ending
in "-3d" (every ht3d delivery must keep that). Existing bookings are never moved.
Tests: tests/test_publisher_3d_first.py.

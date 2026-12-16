
## YouTube posting limit (found 2026-12-15)
Buffer allows the How It Ticks YouTube channel only ONE post a day ("maximum number of posts YouTube allows in a day (1)").
We had two YouTube slots (12:30 and 16:30), so every second YouTube post failed in Buffer (the ballpoint pen on Dec 14 and
5 older ones). Fix: posting-slots.json has one YouTube slot (12:30 CT); publish/youtube_one_a_day.py released the extra
bookings (Dec 15, 16, 17 at 16:30) and the publisher rebooked them one a day. TikTok and Instagram keep two a day.
The pen was reposted on YouTube Dec 15 12:30 PM CT (publish/priority_today.py, now reusable: PRIORITY and PLATFORMS inputs).
To post two a day on YouTube, upload through the YouTube API instead (needs a one-time YouTube key for this channel).

## Build style test (2026-12-15, owner yes 20:30 CT)
First film: vacuum_v2 ("A vacuum cleaner doesn't suck. The air pushes."), storytelling from the codebruh study, our realistic
shiny 3D look, no people. Full template in shelfmade-dashboard docs/HT3D.md "Build style template". Here: queue entries with
`"style_test"` may be 40 to 92 s, get videos.json `"no_post": true` and the `style-test` label; never_post() in ce_publisher.py
keeps them out of Buffer and the YouTube API publisher; ce_autopilot.py leaves style-test cards to the owner.

Owner review 2026-12-16 of the vacuum test (card #158): "we don't need subtitle", and the "that's how" ending should be more
attractive; everything else perfect. Rule now: build films carry NO burned subtitles or text, and end on a short payoff that
echoes the title, then a mid-sentence hook into the first line. v3 delivered as card #159 (ce-20261216-0420-vacuumv3,
no_post, same picture, new last line "It never sucked. The air pushed. Which is why", -16 LUFS stereo); #158 closed as superseded.

## Title rule: curiosity titles (2026-12-15, owner: "rename all everything like that")
Best titles name the hidden part or the surprise: "Why a Tiny Ball Locks Your Seatbelt" (1,186 views), "How a Tiny Ball Makes
Your Pen Write" (1,087), "Why the Orange Carrier Turns Slower" (1,322). Weakest: "How a Retractable Dog Leash Works" (309).
Rule: still How/Why + 4-8 words + one ⚙️ at the end (title_ok), but never "How a X Works". Say the hidden part (spring, gas,
scissors, siphon) or the surprise (needs no battery, never sees your car). Every claim must be true and shown in the film.
ce_publisher.title_plain() prints a NOTE for the old form (warning only). Renamed 2026-12-15 in videos.json, review index and
ht3d-cpu-queue.json (table in shelfmade-dashboard docs/HT3D.md). Booked Buffer posts re-titled with
publish/retitle_posts.py (workflow ce-retitle-posts: books a new post at the same time, then deletes the old one).


## YouTube posting limit (found 2026-12-15)
Buffer allows the How It Ticks YouTube channel only ONE post a day ("maximum number of posts YouTube allows in a day (1)").
We had two YouTube slots (12:30 and 16:30), so every second YouTube post failed in Buffer (the ballpoint pen on Dec 14 and
5 older ones). Fix: posting-slots.json has one YouTube slot (12:30 CT); publish/youtube_one_a_day.py released the extra
bookings (Dec 15, 16, 17 at 16:30) and the publisher rebooked them one a day. TikTok and Instagram keep two a day.
The pen was reposted on YouTube Dec 15 12:30 PM CT (publish/priority_today.py, now reusable: PRIORITY and PLATFORMS inputs).
To post two a day on YouTube, upload through the YouTube API instead (needs a one-time YouTube key for this channel).

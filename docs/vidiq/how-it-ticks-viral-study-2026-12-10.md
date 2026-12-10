# How It Ticks: viral study 1 (Dec 10, 2026)

Source: vidIQ outliers, Shorts about how machines work, channels under 200k subscribers, 100k+ views, 2%+ engagement.
How It Ticks today: 17 videos, about 5,300 views, 5 subscribers.

## What the winners do
| Video | Channel size | Views | Pattern |
|---|---|---|---|
| How Two Simple Wheels Led to the Invention of Modern Gearboxes | 70.5k | 2.4M (689x its normal) | build-up from a simple thing |
| How You Accidentally Invented the Railway Locomotive | 26.4k | 2.2M | build-up, speaks to "you" |
| How a Radial Engine Works (pixel art, 25 s) | 32.4k | 2.2M | very short, one machine, clean loop |
| Your engine gets hot enough to melt itself | 45.7k | 908k | shocking fact as the title |
| How a Kettle Becomes a Steam Engine | 4.4k | 445k (32x) | build-up from a kitchen object |
| How a Kettle on a Skateboard Becomes a Steam Train | 13.1k | 118k | build-up |

## The lesson
The biggest hits start from something everyone knows (two wheels, a kettle) and add one part at a time until it is the machine.
The title tells that story: "How X Becomes Y".

## What we built (Dec 10)
1. `studio_lib/variety.py`: a fifth opening style in the rotation, "build it up": start from the one simple part everyone knows and say what adding the next part does.
2. `studio_lib/director.py`: the title prompt offers the "How Two Simple Wheels Become a Gearbox" style, only when true for the machine and its shown parts.
3. Test: tests/studio/test_viral_buildup_style.py.

## Built Dec 10: the build-up picture
4. `studio_lib/buildup.py`: when a video gets the build-up opening style, its opening beat starts with the first part alone and adds
   one part at a time, in drawing order, until the whole machine stands by 75% of the beat. The rest of the video is unchanged.
   Part names are read from each machine's own draw() (36 machines, 2 to 8 parts each), so no machine needed new code.
   Machines with fewer than 3 parts (pin lock) keep the normal opening.
5. `studio_lib/director.py` marks the plan `buildup` when the hook style is the build-up style; `studio_lib/picture_check.py`
   looks at the opening beat once the machine is complete (80% and 92%), so partly built frames are never judged as broken.
6. Checked on real renders: winch crane (frame, drum, gears, crank, rope, crate) and drum brake. Test: tests/studio/test_buildup_opening.py.
   All 285 studio tests pass.

## Check
Around Dec 23: compare views and average watched for build-up videos against the others.

## First result (Dec 10, 22:50 UTC): shorter Shorts are winning
Public numbers via vidIQ, channel UCXjX-Qu_SeFJN-oV4C2JjSQ:

| Short | Posted (UTC) | Length | Views | Likes |
|---|---|---|---|---|
| Why Rotor Tips Never Leave the Wall | Dec 10 18:31 | 34 s | 822 in about 4 h (about 205 an hour) | 21 |
| Why the Orange Carrier Turns Slower | Dec 10 22:30 | 37 s | 101 in about 20 min | 1 |
| Why Ball Bearings Enable Smooth Shaft Spin | Dec 9 22:30 | 49 s | 847 in a day | 7 |
| Why a Stapler Bends Staples Only With Paper | Dec 9 18:31 | 51 s | 412 | 2 |
| Older 52 to 58 s Shorts (Nov 20 to 28) | | 52-58 s | 82 to 343 each | 0-7 |

Rotor Tips is the fastest start the channel has had: about 205 views an hour, 21 likes, and the owner saw a new
subscriber in the first hours. It is the shortest video so far (34 s) and one of the first made under the Dec 9
length rule (25 to 45 s, `studio_lib/short_format.py`). The two older hits were also short (39 s and 48 s).
Title pattern that keeps working: "Why X Never/Only Y", a familiar part plus a surprising rule.
Keep the 25 to 45 s rule. Check again around Dec 23 with the build-up test.

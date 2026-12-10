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

"""Build-up opening (vidIQ study 2026-12-10, docs/vidiq/how-it-ticks-viral-study-2026-12-10.md).
The biggest small-channel hits build the machine up from one simple part. In a build-up video the opening beat starts
with the first part alone and adds one part at a time, in drawing order, until the whole machine stands by 75% of the beat.
Every machine's draw(s,t,tl,hidden) already skips any part named in `hidden`, so this works for every machine with no new code.
The picture check looks at the opening beat after the machine is complete (picture_check.sample_times)."""
import inspect, re

DONE_AT = .75          # share of the opening beat by which every part is shown
SKIP = ('cover',)      # the cover stays off while the machine is being built


def parts_of(module):
    """Part names in the order draw() paints them, read from its `'name' not in hidden` tests."""
    try:
        src = inspect.getsource(module.draw)
    except (OSError, TypeError, AttributeError):
        return []
    out = []
    for name in re.findall(r"""['"]([a-z_][a-z0-9_]*)['"]\s+not\s+in\s+hidden""", src):
        if name not in out and name not in SKIP:
            out.append(name)
    return out


def hidden_at(t, tl, parts):
    """Parts still hidden at time t. Empty after the build-up, so the rest of the video is untouched."""
    if len(parts) < 3 or not tl.get('beats'):
        return ()
    b = tl['beats'][0]
    span = (float(b['end']) - float(b['start'])) * DONE_AT
    if span <= 0 or t >= float(b['start']) + span:
        return ()
    u = max(0., (t - float(b['start'])) / span)
    shown = 1 + int(u * len(parts))
    return tuple(parts[shown:]) + SKIP


def wanted(style):
    """A video uses the build-up opening when its hook style is the build-up style (studio_lib.variety.HOOKS)."""
    return str(style or '').startswith('build it up')

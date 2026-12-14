"""One place for the Short's length (2026-12-09, from the channel's own YouTube data).

Nov 1 to Dec 9: the two best Shorts were 39 s and 48 s (about 1,200 views each); the 57-58 s Shorts kept only 20-38%
of viewers and got 82-97 views. The system had drifted longer over time. A Short now aims at about 30-35 seconds.
"""
import os
# 2026-12-13 owner: "a little longer, more attractive and exciting": about 45-50 s, more happening in every beat.
BEAT_WORDS=(8,20)        # each of the eight lines
TOTAL_WORDS=(110,135)    # whole script: about 45-50 s at the studio voice's pace
PREFER_WORDS=(118,130)
OPENING_WORDS=(6,14)     # the first question and the first reveal
SECONDS=(36.0,56.0)      # measured, finished video

# 2026-12-13 owner: How It Ticks explains too little. LONG format: about one minute, each part added and explained in turn
# from the smallest part up to the whole machine. Used only when the run sets CE_FORMAT=long (an authored plan with
# "format": "long" sets it in the factory workflow).
SHORT_RULES=dict(BEAT_WORDS=BEAT_WORDS,TOTAL_WORDS=TOTAL_WORDS,PREFER_WORDS=PREFER_WORDS,OPENING_WORDS=OPENING_WORDS,SECONDS=SECONDS)
LONG_RULES=dict(BEAT_WORDS=(8,26),TOTAL_WORDS=(130,170),PREFER_WORDS=(145,162),OPENING_WORDS=(6,22),SECONDS=(45.0,66.0))
# Hand-written plans from before Dec 13 were written for the 30-35 s rules; they keep them (no "format" in the plan).
LEGACY_RULES=dict(BEAT_WORDS=(6,16),TOTAL_WORDS=(75,105),PREFER_WORDS=(85,98),OPENING_WORDS=(6,11),SECONDS=(25.0,45.0))
PROFILES={'long':LONG_RULES,'legacy':LEGACY_RULES,'short':SHORT_RULES}
LONG=os.environ.get('CE_FORMAT')=='long'
globals().update(PROFILES.get(os.environ.get('CE_FORMAT',''),SHORT_RULES))

def use(fmt):
    """Switch the length rules in this process ('long' or 'short'); for tests and checks of a single plan."""
    globals().update(PROFILES.get(fmt,SHORT_RULES))

def beat_ok(text):return isinstance(text,str) and BEAT_WORDS[0]<=len(text.split())<=BEAT_WORDS[1]
def beat_rule():return '%d-%d words'%BEAT_WORDS
def total_rule():return '%d-%d words'%TOTAL_WORDS

"""One place for the Short's length (2026-12-09, from the channel's own YouTube data).

Nov 1 to Dec 9: the two best Shorts were 39 s and 48 s (about 1,200 views each); the 57-58 s Shorts kept only 20-38%
of viewers and got 82-97 views. The system had drifted longer over time. A Short now aims at about 30-35 seconds.
"""
BEAT_WORDS=(6,16)        # each of the eight lines
TOTAL_WORDS=(75,105)     # whole script: about 30-35 s at the studio voice's pace
PREFER_WORDS=(85,98)
OPENING_WORDS=(6,11)     # the first question and the first reveal
SECONDS=(25.0,45.0)      # measured, finished video

def beat_ok(text):return isinstance(text,str) and BEAT_WORDS[0]<=len(text.split())<=BEAT_WORDS[1]
def beat_rule():return '%d-%d words'%BEAT_WORDS
def total_rule():return '%d-%d words'%TOTAL_WORDS

from studio_lib.narration_timing import measured_matches, tokens


def heard(text): return [t for w in text.split() for t in tokens(w)]


def test_exact_match_still_wins():
    assert measured_matches(heard('a big drive gear turns'), tokens('big drive gear')) == [(1, 3)]


def test_misheard_rare_word_is_accepted_when_close():
    # tiny.en heard 'pinyon' for 'pinion' and 'pocket' for 'pockets'
    assert measured_matches(heard('meshed with a small spool pinyon'), tokens('spool pinion')) == [(4, 5)]
    assert measured_matches(heard('trapping little pocket of water'), tokens('little pockets')) == [(1, 2)]


def test_unrelated_words_are_not_accepted():
    assert measured_matches(heard('the handle turns a big gear'), tokens('spool pinion')) == []


def test_two_equally_good_places_are_refused():
    assert measured_matches(heard('the spring and the spring'), tokens('the sprung')) == []

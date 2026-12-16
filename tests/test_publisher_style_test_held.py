"""Owner 2026-12-15: a STYLE TEST video (videos.json "no_post": true) is review only. Approving it (Saved) never posts or
schedules it: Buffer (ce_publisher) and the YouTube API (shelfmade-dashboard tools/yt_ht.py) both use never_post."""
import ce_publisher as P


def test_style_test_never_posts():
    assert P.never_post({'tag': 'ce-20261215-2045-vacuumv2'}, set(), {'ce-20261215-2045-vacuumv2'})
    assert not P.never_post({'tag': 'ce-20261214-1637-toaster'}, set(), {'ce-20261215-2045-vacuumv2'})
    assert P.never_post({'tag': 'ce-20261215-0130-gearyep001'}, set(), set())


def test_publisher_filters_with_never_post():
    src = open('ce_publisher.py').read()
    assert "not never_post(i, kids, held)" in src


def test_autopilot_leaves_style_tests_to_the_owner():
    assert "if 'style-test' in names: continue" in open('ce_autopilot.py').read()

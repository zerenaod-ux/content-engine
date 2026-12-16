"""Geary Town (kids channel, 2026-12-15): kids review items never post through How It Ticks publishing,
and the autopilot never approves them."""
import pytest

import ce_publisher as P


def test_kids_tags_are_recognised():
    assert P.is_kids({'tag': 'ce-20261215-0130-gearyep001'}, set())
    assert P.is_kids({'tag': 'x', 'channel': 'geary-town'}, set())
    assert P.is_kids({'tag': 'ce-1'}, {'ce-1'})
    assert not P.is_kids({'tag': 'ce-20261214-1637-toaster'}, set())


def test_create_post_refuses_a_kids_video():
    inp = {'assets': [{'video': {'url': 'https://github.com/zerenaod-ux/shelfmade-dashboard/releases/download/'
                                         'ce-20261215-0130-gearyep001/ce-20261215-0130-gearyep001.mp4'}}]}
    with pytest.raises(SystemExit):
        P.create_approved_post(inp)


def test_autopilot_skips_kids_cards():
    src = open('ce_autopilot.py').read()
    assert "if 'kids' in names or 'eri' in names: continue" in src


def test_eri_doodles_never_posted_here():
    import ce_publisher as P
    assert P.is_kids({'tag': 'ce-20261215-1840-eriep001'}, set())
    assert P.is_kids({'tag': 'x', 'channel': 'eri-doodles'}, set())

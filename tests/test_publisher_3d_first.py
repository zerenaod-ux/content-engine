import ce_publisher as P


def test_3d_videos_post_before_newer_2d():
    approved = [{'tag': 'old-2d', 'reviewed_at': '2026-12-11'}, {'tag': 'new-2d', 'reviewed_at': '2026-12-16'},
                {'tag': 'a-3d', 'reviewed_at': '2026-12-14'}, {'tag': 'b-3d', 'reviewed_at': '2026-12-15'}]
    state = {'done': {'b-3d/youtube': {}}}
    order = [i['tag'] for i in P.newest_waiting(approved, state, 'youtube', three_d={'a-3d', 'b-3d'})]
    assert order == ['a-3d', 'new-2d', 'old-2d']        # b-3d already booked on YouTube
    assert [i['tag'] for i in P.newest_waiting(approved, state, 'tiktok', three_d={'a-3d', 'b-3d'})][:2] == ['b-3d', 'a-3d']


def test_real_list_marks_the_12_3d_videos():
    assert len(P.three_d_tags()) >= 12

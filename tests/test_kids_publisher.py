import datetime, json, importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('kp', Path(__file__).resolve().parents[1] / 'publish' / 'kids_publisher.py')
kp = importlib.util.module_from_spec(spec); spec.loader.exec_module(kp)
CFG = json.loads((Path(__file__).resolve().parents[1] / 'data' / 'scenes' / 'kids-publish.json').read_text())


def test_every_post_is_made_for_kids_education_youtube_only():
    for kind in ('episode', 'short'):
        inp = kp.post_input(CFG, kind, 'https://x/v.mp4', 'Geary and the Five Balloons', '2026-12-16T13:30:00.000Z')
        yt = inp['metadata']['youtube']
        assert yt['madeForKids'] is True and yt['categoryId'] == '27' and list(inp['metadata']) == ['youtube']
        assert inp['channelId'] == '6b20c949b77058c040ca5b1f'
        assert yt['type'] == ('regularVideo' if kind == 'episode' else 'short')


def test_episode_slots_mon_wed_fri_730_central():
    now = datetime.datetime(2026, 12, 15, 4, 0, tzinfo=datetime.timezone.utc)   # Mon Dec 14, 10 PM CT
    s = kp.slots('episode', CFG, set(), now)[:3]
    assert s == ['2026-12-16T13:30:00.000Z', '2026-12-18T13:30:00.000Z', '2026-12-21T13:30:00.000Z']   # Wed, Fri, Mon
    assert all(datetime.datetime.strptime(x, '%Y-%m-%dT%H:%M:%S.000Z').weekday() != 6 for x in kp.slots('short', CFG, set(), now))


def test_only_approved_kids_videos_wait(tmp_path, monkeypatch):
    (tmp_path / 'v.json').write_text(json.dumps([
        {'tag': 'ce-20261214-2330-gearyep001', 'channel': 'geary-town', 'title': 'T', 'video': 'u', 'shorts': ['s1', 's2']},
        {'tag': 'ce-20261214-1641-chairlift', 'title': 'HIT', 'video': 'h'}]))
    (tmp_path / 'i.json').write_text(json.dumps({'items': [
        {'tag': 'ce-20261214-2330-gearyep001', 'folder': 'saved'}, {'tag': 'ce-20261214-1641-chairlift', 'folder': 'saved'}]}))
    monkeypatch.setattr(kp, 'VIDEOS', tmp_path / 'v.json'); monkeypatch.setattr(kp, 'INDEX', tmp_path / 'i.json')
    w = kp.waiting(dict(CFG, hold_shorts=False), {'done': {'ce-20261214-2330-gearyep001/short1': {}}})
    assert [k for k, *_ in w] == ['ce-20261214-2330-gearyep001/short2']   # episodes go straight to YouTube now

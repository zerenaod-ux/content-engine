"""Owner request 2026-12-14 14:42 CT: the 10 new 3D videos post first, from Dec 15, 2 a day on YouTube, TikTok and Instagram.
Future bookings of OTHER videos (from tomorrow on) are cancelled in Buffer and released from publish/state.json, so the normal
publisher books them again after the 3D ones. Nothing is lost: they stay approved in Saved. Buffer holds at most CAP posts per
channel, so the rest of the 3D list is booked by the normal publisher as room frees (it takes the newest approved first).
Usage: PYTHONPATH=. python publish/priority_3d.py"""
import datetime, json
from pathlib import Path
from zoneinfo import ZoneInfo
import ce_publisher as P

ORDER = ['ce-20261214-1936', 'ce-20261214-1905', 'ce-20261214-1906', 'ce-20261214-1825', 'ce-20261214-1935',
         'ce-20261214-1840', 'ce-20261214-1955', 'ce-20261214-2005', 'ce-20261214-1925', 'ce-20261214-1826']
CAP = 6
TZ = ZoneInfo(P.CFG.get('timezone', 'America/Chicago'))


def slots(platform, start_day, n):
    out, day = [], start_day
    while len(out) < n:
        for hm in P.CFG['slots'][platform]:
            h, m = map(int, hm.split(':'))
            out.append(datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=TZ).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:00.000Z'))
        day += datetime.timedelta(days=1)
    return out[:n]


def main():
    if not P.LIVE: raise SystemExit('Posting switch is off; nothing changed.')
    idx = {i['tag']: i for i in json.loads(Path('data/scenes/review/index.json').read_text())['items']}
    order = [t for t in ORDER if idx.get(t, {}).get('folder') == 'saved']
    state = json.loads(P.STATE.read_text())
    by_remote = {v['remote']: k for k, v in state['done'].items() if isinstance(v, dict) and v.get('remote')}
    org = P.api('{account{organizations{id}}}')['data']['account']['organizations'][0]['id']
    res = P.api('query($i:PostsInput!){posts(first:100,input:$i){edges{node{id channelService status dueAt}}}}',
                {'i': {'organizationId': org, 'filter': {'channelIds': list(P.CHANNELS.values()), 'status': ['scheduled', 'sending']}}})
    posts = [e['node'] for e in res['data']['posts']['edges']]
    now = datetime.datetime.now(TZ); tomorrow = (now + datetime.timedelta(days=1)).date()
    cut = datetime.datetime(tomorrow.year, tomorrow.month, tomorrow.day, tzinfo=TZ).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M')
    report = []
    for plat in P.CHANNELS:
        mine = [p for p in posts if p['channelService'] == plat]
        for p in [p for p in mine if p['status'] == 'scheduled' and (p.get('dueAt') or '') >= cut]:
            k = by_remote.get(p['id'], '')
            if k.split('/')[0] in order: continue
            r = P.api('mutation($i:DeletePostInput!){deletePost(input:$i){... on DeletePostSuccess{id} ... on MutationError{message}}}', {'i': {'id': p['id']}})
            if (r.get('data') or {}).get('deletePost', {}).get('id') != p['id']: raise SystemExit(f'Buffer did not confirm moving {p["id"]}')
            state['done'].pop(k, None); report.append(f'{plat}: moved {k or p["id"]} ({p["dueAt"][:16]}) back in line')
            P.STATE.write_text(json.dumps(state, indent=1))
        held = sum(1 for p in mine if (p.get('dueAt') or '') < cut)   # today's posts still waiting
        room = max(0, CAP - held); todo = [t for t in order if f'{t}/{plat}' not in state['done']][:room]
        for tag, due in zip(todo, slots(plat, tomorrow, len(todo))):
            title = next((x.get('title') for x in json.loads(Path('data/scenes/videos.json').read_text()) if x['tag'] == tag), tag)
            if not P.title_ok(title): title = title.rstrip() + ' \u2699\ufe0f'
            if not P.title_ok(title): report.append(f'{plat}: {tag} title breaks the rule: {title}'); continue
            meta = {'youtube': {'title': title[:100], 'privacy': 'public', 'madeForKids': False, 'notifySubscribers': True, 'categoryId': '27'},
                    'instagram': {'type': 'reel', 'shouldShareToFeed': True}, 'tiktok': {'title': title[:90]}}[plat]
            inp = {'channelId': P.CHANNELS[plat], 'text': title + '\n\n' + P.TAGS, 'schedulingType': 'automatic', 'mode': 'customScheduled',
                   'needsApproval': False, 'saveToDraft': False, 'assets': [{'video': {'url': P.video_url(tag), 'metadata': {'thumbnailOffset': 1000}}}],
                   'metadata': {plat: meta}, 'dueAt': due}
            cp = ((P.create_approved_post(inp).get('data') or {}).get('createPost') or {})
            if not cp.get('post'): report.append(f'{plat} {due}: {tag} NOT booked: {json.dumps(cp)[:160]}'); continue
            state['done'][f'{tag}/{plat}'] = {'remote': cp['post']['id'], 'due': due, 'at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 'priority': 'owner 3D first 2026-12-14'}
            P.STATE.write_text(json.dumps(state, indent=1)); report.append(f'{plat} {due}: booked {tag} "{title}"')
    print('\n'.join(report)); Path('priority-report.txt').write_text('\n'.join(report) + '\n')
    if any('NOT booked' in r for r in report): raise SystemExit(1)


if __name__ == '__main__':
    main()

"""Owner request 2026-12-14 07:25 CT: post the two approved 3D videos TODAY, first in line, on YouTube, TikTok and Instagram.
Today's bookings in those slots are cancelled in Buffer and released (removed from publish/state.json) so the normal
publisher books them again in the next free slots. Nothing is lost: those videos stay approved in Saved.
Usage: python publish/priority_today.py   (needs BUFFER_TOKEN and the live switch on)"""
import datetime, json
from pathlib import Path
from zoneinfo import ZoneInfo
import ce_publisher as P

FIRST = [('ce-20261214-0905', 'Why a Tiny Ball Locks Your Seatbelt ⚙️'),   # owner order: seatbelt, then pen
         ('ce-20261214-0942', 'How a Tiny Ball Makes Your Pen Write ⚙️')]
import os
if os.environ.get('PRIORITY'):   # 2026-12-15: reusable: PRIORITY='tag|title;tag|title' and PLATFORMS='youtube' (default all three)
    FIRST = [tuple(x.split('|', 1)) for x in os.environ['PRIORITY'].split(';') if '|' in x]
ONLY = [p for p in os.environ.get('PLATFORMS', '').split(',') if p]
TZ = ZoneInfo(P.CFG.get('timezone', 'America/Chicago'))


def today_slots(platform, now):
    day = now.astimezone(TZ).date(); out = []
    for hm in P.CFG['slots'][platform]:
        h, m = map(int, hm.split(':'))
        t = datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=TZ).astimezone(datetime.timezone.utc)
        if t > now + datetime.timedelta(minutes=int(P.CFG.get('min_lead_minutes', 10))):
            out.append(t.strftime('%Y-%m-%dT%H:%M:00.000Z'))
    return out


def main():
    if not P.LIVE: raise SystemExit('Posting switch is off; nothing changed.')
    idx = json.loads(Path('data/scenes/review/index.json').read_text())
    saved = {i['tag'] for i in idx['items'] if i.get('folder') == 'saved'}
    for tag, title in FIRST:
        if tag not in saved: raise SystemExit(f'{tag} is not approved (Saved); nothing changed.')
        if not P.title_ok(title): raise SystemExit(f'title breaks the title rule: {title}')
    state = json.loads(P.STATE.read_text()) if P.STATE.exists() else {'done': {}}
    by_remote = {v['remote']: k for k, v in state['done'].items() if isinstance(v, dict) and v.get('remote')}
    org = P.api('{account{organizations{id}}}')['data']['account']['organizations'][0]['id']
    res = P.api('query($i:PostsInput!){posts(first:100,input:$i){edges{node{id channelService status dueAt}}}}',
                {'i': {'organizationId': org, 'filter': {'channelIds': list(P.CHANNELS.values()), 'status': ['scheduled', 'sending']}}})
    if res.get('errors') and not res.get('data'): raise SystemExit('Buffer read failed: ' + json.dumps(res)[:300])
    posts = [e['node'] for e in res['data']['posts']['edges']]
    now = datetime.datetime.now(datetime.timezone.utc); report = []
    for plat in P.CHANNELS:
        if ONLY and plat not in ONLY: continue
        slots = today_slots(plat, now)
        for (tag, title), due in zip(FIRST, slots):
            if f'{tag}/{plat}' in state['done']:
                report.append(f'{plat} {due}: {tag} already booked'); continue
            for p in [p for p in posts if p['channelService'] == plat and (p.get('dueAt') or '')[:16] == due[:16]]:
                if p['status'] != 'scheduled': raise SystemExit(f'{plat} {due} is {p["status"]}; not touching it')
                r = P.api('mutation($i:DeletePostInput!){deletePost(input:$i){... on DeletePostSuccess{id} ... on MutationError{message}}}', {'i': {'id': p['id']}})
                if (r.get('data') or {}).get('deletePost', {}).get('id') != p['id']: raise SystemExit(f'Buffer did not confirm moving {p["id"]}: {json.dumps(r)[:200]}')
                old = by_remote.get(p['id'])
                if old: state['done'].pop(old, None)
                report.append(f'{plat} {due}: moved {old or p["id"]} back in line')
                P.STATE.write_text(json.dumps(state, indent=1))
            meta = {'youtube': {'title': title[:100], 'privacy': 'public', 'madeForKids': False, 'notifySubscribers': True, 'categoryId': '27'},
                    'instagram': {'type': 'reel', 'shouldShareToFeed': True}, 'tiktok': {'title': title[:90]}}[plat]
            inp = {'channelId': P.CHANNELS[plat], 'text': title + '\n\n' + P.TAGS, 'schedulingType': 'automatic', 'mode': 'customScheduled',
                   'needsApproval': False, 'saveToDraft': False, 'assets': [{'video': {'url': P.video_url(tag), 'metadata': {'thumbnailOffset': 1000}}}],
                   'metadata': {plat: meta}, 'dueAt': due}
            cp = ((P.create_approved_post(inp).get('data') or {}).get('createPost') or {})
            if not cp.get('post'): report.append(f'{plat} {due}: {tag} NOT booked: {json.dumps(cp)[:160]}'); continue
            state['done'][f'{tag}/{plat}'] = {'remote': cp['post']['id'], 'due': due, 'at': now.isoformat(timespec='seconds'), 'priority': 'owner 2026-12-14'}
            P.STATE.write_text(json.dumps(state, indent=1)); report.append(f'{plat} {due}: booked {tag} "{title}"')
    print('\n'.join(report)); Path('priority-report.txt').write_text('\n'.join(report) + '\n')
    if any('NOT booked' in r for r in report): raise SystemExit(1)


if __name__ == '__main__':
    main()

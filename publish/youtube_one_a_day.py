"""2026-12-15 fix: Buffer now allows the How It Ticks YouTube channel only ONE post a day ("You have already scheduled the
maximum number of posts YouTube allows in a day (1)"). Two YouTube slots a day made every second post fail in Buffer
(the pen on Dec 14 and 5 more before). This releases every extra booked YouTube post (keeps the first one each
Chicago day; with FREE_TODAY=1 also releases today's) and takes it out of publish/state.json, so the normal publisher
books it again on the next free day. Nothing is lost: the videos stay approved."""
import datetime, json, os
from zoneinfo import ZoneInfo
import ce_publisher as P

TZ = ZoneInfo('America/Chicago')
if not P.LIVE: raise SystemExit('Posting switch is off; nothing changed.')
state = json.loads(P.STATE.read_text()); by_remote = {v['remote']: k for k, v in state['done'].items() if isinstance(v, dict) and v.get('remote')}
org = P.api('{account{organizations{id}}}')['data']['account']['organizations'][0]['id']
res = P.api('query($i:PostsInput!){posts(first:100,input:$i){edges{node{id channelService status dueAt}}}}',
            {'i': {'organizationId': org, 'filter': {'channelIds': [P.CHANNELS['youtube']], 'status': ['scheduled']}}})
posts = sorted([e['node'] for e in res['data']['posts']['edges'] if e['node'].get('dueAt')], key=lambda p: p['dueAt'])
today = datetime.datetime.now(TZ).date(); seen = set()
for p in posts:
    d = datetime.datetime.fromisoformat(p['dueAt'].replace('Z', '+00:00')).astimezone(TZ).date()
    keep = d not in seen and not (d == today and os.environ.get('FREE_TODAY') == '1'); seen.add(d)
    if keep: print('keep', p['dueAt'], by_remote.get(p['id'])); continue
    r = P.api('mutation($i:DeletePostInput!){deletePost(input:$i){... on DeletePostSuccess{id} ... on MutationError{message}}}', {'i': {'id': p['id']}})
    ok = (r.get('data') or {}).get('deletePost', {}).get('id') == p['id']; k = by_remote.get(p['id'])
    if ok and k: state['done'].pop(k, None)
    print('released' if ok else 'NOT released', p['dueAt'], k, '' if ok else json.dumps(r)[:200])
    P.STATE.write_text(json.dumps(state, indent=1))

"""Geary Town publisher (owner 2026-12-14; Shorts only since 2026-12-15, full episodes go straight to YouTube from
shelfmade-dashboard kids_engine/yt_kids.py): books approved Geary Town Shorts on the Geary Town
YouTube channel through Geary Town's OWN Buffer account (secret GEARY_BUFFER_TOKEN, channel 6b20c949b77058c040ca5b1f).
YouTube only: TikTok and Instagram are 13+ and are not used for this channel.

Rules for every post: madeForKids true, category Education (27), notify subscribers, the AI flag as set in
data/scenes/kids-publish.json (voices are AI made). Approved = a review card with label "kids" that Naod approved
(review index folder "saved"). The autopilot never approves kids cards.
Schedule (America/Chicago, data/scenes/kids-publish.json): episodes Mon/Wed/Fri 07:30, Shorts every day but Sunday 16:00.
State: publish/state-kids.json. Nothing booked twice; failures are recorded and retried on the next run.
Usage: python publish/kids_publisher.py            (dry run)
       PUBLISH_LIVE=1 python publish/kids_publisher.py"""
import datetime, json, os, sys, urllib.error, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CFG_P = ROOT / 'data' / 'scenes' / 'kids-publish.json'
STATE = ROOT / 'publish' / 'state-kids.json'
INDEX = ROOT / 'data' / 'scenes' / 'review' / 'index.json'
VIDEOS = ROOT / 'data' / 'scenes' / 'videos.json'
TOKEN = os.environ.get('GEARY_BUFFER_TOKEN', '').strip()
LIVE = os.environ.get('PUBLISH_LIVE') == '1'
FOOTER = ('\n\nGeary Town: gentle 3D stories for little learners ages 2 to 5. Learn colors, numbers, shapes, feelings and '
          'kindness with Geary and his vehicle friends.\n\nAnimation made with computer tools by Geary Town.\n\n#GearyTown #KidsLearning #Preschool')


def api(doc, variables=None):
    req = urllib.request.Request('https://api.buffer.com', json.dumps({'query': doc, 'variables': variables or {}}).encode(),
                                 {'Authorization': 'Bearer ' + TOKEN, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: return json.load(e)
        except ValueError: return {'errors': [{'message': f'HTTP {e.code}'}]}


def load(p, d):
    try: return json.loads(Path(p).read_text())
    except (OSError, ValueError): return d


def slots(kind, cfg, taken, now):
    tz = ZoneInfo(cfg['timezone']); rule = cfg['slots'][kind]
    h, m = (int(x) for x in rule['time'].split(':')); earliest = now.astimezone(tz) + datetime.timedelta(minutes=20)
    out = []
    for off in range(0, 21):
        d = (now.astimezone(tz) + datetime.timedelta(days=off)).date()
        if d.weekday() not in rule['weekdays']: continue
        s = datetime.datetime(d.year, d.month, d.day, h, m, tzinfo=tz)
        z = s.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        if s >= earliest and z not in taken and z[:10] not in {t[:10] for t in taken}: out.append(z)   # 1 post a day (YouTube limit via Buffer)
    return out


def waiting(cfg, state):
    """[(key, kind, item, url, title)] approved kids videos not booked yet, oldest approval first."""
    vids = {v['tag']: v for v in load(VIDEOS, []) if v.get('channel') == 'geary-town'}
    items = sorted((i for i in load(INDEX, {'items': []}).get('items', []) if i.get('folder') == 'saved' and i.get('tag') in vids),
                   key=lambda i: i.get('reviewed_at', ''))
    out = []
    for i in items:
        v = vids[i['tag']]; title = (v.get('title') or 'Geary Town').strip()
        # 2026-12-15 owner rule: FULL episodes go straight to YouTube (shelfmade-dashboard kids_engine/yt_kids.py); Buffer posts Shorts only
        if cfg.get('episodes_via_buffer') and f"{i['tag']}/episode" not in state['done']: out.append((f"{i['tag']}/episode", 'episode', v, v['video'], title))
        for k, s in enumerate([] if cfg.get('hold_shorts') else (v.get('shorts') or []), 1):   # hold_shorts: re-cut in progress
            n = len(v.get('shorts') or [])   # 2026-12-15: Shorts are the whole episode in parts, so the title says which part
            key = f"{i['tag']}/{'part' if '-part' in s else 'short'}{k}"
            if key not in state['done'] and key not in state.get('cancelled', {}): out.append((key, 'short', v, s, title + (f' (Part {k} of {n})' if '-part' in s and n > 1 else '')))
    return out


def post_input(cfg, kind, url, title, due):
    t = (title + (' | Geary Town' if kind == 'episode' else ''))[:100]
    meta = {'title': t, 'privacy': 'public', 'madeForKids': True, 'notifySubscribers': True, 'categoryId': '27',
            'isAiGenerated': bool(cfg.get('ai_label', True)), 'type': 'regularVideo' if kind == 'episode' else 'short'}
    return {'channelId': cfg['buffer_channel_id'], 'text': title + FOOTER, 'schedulingType': 'automatic', 'mode': 'customScheduled',
            'needsApproval': False, 'saveToDraft': False, 'dueAt': due,
            'assets': [{'video': {'url': url, 'metadata': {'thumbnailOffset': 1000}}}], 'metadata': {'youtube': meta}}


def main(now=None):
    cfg = load(CFG_P, {})
    if not cfg.get('enabled'): print('Geary Town publishing is off (data/scenes/kids-publish.json)'); return 0
    state = load(STATE, {'done': {}, 'failed': {}}); now = now or datetime.datetime.now(datetime.timezone.utc)
    if LIVE and TOKEN:   # connection check every run: the token works and can see the Geary Town channel
        orgs = ((api('{account{organizations{id}}}').get('data') or {}).get('account') or {}).get('organizations') or []
        ch = api('query($i:ChannelsInput!){channels(input:$i){id name service}}', {'i': {'organizationId': orgs[0]['id']}}) if orgs else {}
        ids = [c['id'] for c in ((ch.get('data') or {}).get('channels') or [])]
        print('Buffer connection:', 'OK, Geary Town channel visible' if cfg['buffer_channel_id'] in ids else 'PROBLEM ' + json.dumps(ch)[:300])
    for key in list(cfg.get('cancel') or []):   # 2026-12-15: take a booked post back out of Buffer (e.g. Shorts re-cut as parts)
        rid = (state['done'].get(key) or {}).get('remote')
        if not rid: continue
        if not (LIVE and TOKEN): print('would cancel', key, rid); continue
        r = api('mutation($i:DeletePostInput!){deletePost(input:$i){__typename ... on MutationError{message}}}', {'i': {'id': rid}})
        if r.get('data') and (r['data'].get('deletePost') or {}).get('__typename') not in (None, 'MutationError') or 'not found' in json.dumps(r).lower():
            state.setdefault('cancelled', {})[key] = state['done'].pop(key); print('  cancelled', key, rid)
        else:
            print('  cancel FAILED', key, json.dumps(r)[:300])
            m = api('{__type(name:"Mutation"){fields{name}}}'); print('  mutations:', [f['name'] for f in ((m.get('data') or {}).get('__type') or {}).get('fields', [])][:60])
        STATE.write_text(json.dumps(state, indent=1) + '\n')
    todo = waiting(cfg, state)
    taken = {v['due'] for v in state['done'].values() if v.get('due')}
    plan = []
    post_now = set(cfg.get('post_now') or [])   # owner 2026-12-15: these tags post right away (episode now, first Short at 4 PM today)
    for key, kind, v, url, title in todo:
        free = slots(kind, cfg, taken, now)
        if key.split('/')[0] in post_now and kind == 'episode':   # the episode 15 min after booking (still 1 post a day)
            z = (now + datetime.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:00.000Z')
            if z[:10] not in {t[:10] for t in taken}: free = [z] + free
        if not free: continue
        taken.add(free[0]); plan.append((key, kind, url, title, free[0]))
    print(('LIVE' if LIVE else 'DRY-RUN'), f'waiting {len(todo)}, would book {len(plan)}')
    if not LIVE: [print('  ', k, d) for k, _, _, _, d in plan]; return 0
    if not TOKEN: print('No GEARY_BUFFER_TOKEN secret yet: nothing booked'); return 1
    q = 'mutation($input:CreatePostInput!){createPost(input:$input){... on PostActionSuccess{post{id status dueAt}} ... on MutationError{message}}}'
    bad = 0
    for key, kind, url, title, due in plan[:int(cfg.get('max_per_run', 4))]:
        r = api(q, {'input': post_input(cfg, kind, url, title, due)}); cp = ((r.get('data') or {}).get('createPost') or {})
        if cp.get('post'):
            state['done'][key] = {'remote': cp['post']['id'], 'due': due, 'at': now.isoformat(timespec='seconds')}; state['failed'].pop(key, None)
            print('  booked', key, due)
        else:
            bad += 1; state['failed'][key] = {'why': json.dumps(r)[:300], 'at': now.isoformat(timespec='seconds')}; print('  NOT booked', key, json.dumps(r)[:200])
            if 'too many' in json.dumps(r).lower() or 'limit' in json.dumps(r).lower(): break
        STATE.write_text(json.dumps(state, indent=1) + '\n')
    STATE.write_text(json.dumps(state, indent=1) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

"""How It Ticks publisher. DRY-RUN unless PUBLISH_LIVE=1 (repo variable). Only videos the owner APPROVED (folder 'saved' in data/scenes/review/index.json) are posted.
Gives each approved video the next free slot per platform in Buffer (posting-slots.json), never double-posts (publish/state.json remembers every video handed to Buffer)."""
import json, os, sys, datetime, time, urllib.request, urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo
B = Path(__file__).resolve().parent
CFG = json.loads((B / 'posting-slots.json').read_text())
CHANNELS = {'youtube': '6afa575fece6dfde5fdc5616', 'instagram': '6afa5728ece6dfde5fdc52a3', 'tiktok': '6afa56beece6dfde5fdc4be8'}   # Buffer channel ids (no secrets)
def _switch():   # the ONE-TAP switch: publish/live.json {"on": true} (workflow 'how-it-ticks-posting'); repo variable PUBLISH_LIVE=1 also works
    try: on = bool(json.loads((B / 'publish' / 'live.json').read_text()).get('on'))
    except (OSError, ValueError): on = False
    return on or os.environ.get('PUBLISH_LIVE') == '1'
LIVE = _switch()
TOKEN = os.environ.get('BUFFER_TOKEN', '').strip()
STATE = B / 'publish' / 'state.json'
MAX_CREATES = int(os.environ.get('PUBLISH_MAX', '6'))
import re
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u231A-\u23FF]')
# TITLE_STYLE (2026-12-15, docs/HT3D.md "Title rule"): write CURIOSITY titles, not "How a X Works".
#   Name the hidden part or the surprise the film shows, still How/Why + 4-8 words + one emoji at the end.
#   Good: "Why a Tiny Ball Locks Your Seatbelt", "Why the Orange Carrier Turns Slower", "How Trapped Gas Lifts Your Office Chair".
#   Avoid: "How a Retractable Dog Leash Works" (309 views) - plain, tells nothing new. Every claim must be true and shown in the film.
#   2026-12-16: the weekly learning loop (shelfmade-dashboard ht-learn -> docs/app/ht-learning.json) measures which title
#   patterns win on views; studio_lib/winners.py views_hint() feeds that to topic and title writing.
def title_plain(t):   # True for the weak "How a X Works" form; a warning only, never a skip
    return bool(re.match(r'^How (a|an|the|your) .*\bWorks?\b', re.sub(r'[^\w\s\']', '', t).strip(), re.I))
def title_ok(t):   # TITLE_RULE: How/Why, 4-8 words, plain, ONE emoji at the end, no question mark/hashtag/link
    t = re.sub(r'\s+', ' ', str(t or '').replace('\ufe0f', '')).strip(); w = EMOJI.sub('', t).split()
    return bool(re.match(r'^(How|Why)\b', t)) and 4 <= len(w) <= 8 and len(EMOJI.findall(t)) == 1 and bool(EMOJI.search(t[-2:])) and '?' not in t and not re.search(r'#|https?:|@', t) and len(t) <= 70
def repair_title(t):
    """2026-12-10: an approved title with no emoji ('Why a Bascule Drawbridge Lifts for Ships') was skipped on every run and never posted.
    Add the house emoji when it is missing; keep only the last emoji when there are several. Everything else in the title rule still applies."""
    t = re.sub(r'\s+', ' ', str(t or '').replace('\ufe0f', '')).strip()
    found = EMOJI.findall(t)
    base = EMOJI.sub('', t).strip(' -:')
    return (base + ' ' + (found[-1] if found else '\u2699')).strip()
TAGS = '#howitticks #explained #science #howthingswork'

def api(doc, variables=None):
    req = urllib.request.Request('https://api.buffer.com', json.dumps({'query': doc, 'variables': variables or {}}).encode(),
                                 {'Authorization': 'Bearer ' + TOKEN, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)

def load(p, d):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return d

def free_slots(platform, taken, now):
    tz = ZoneInfo(CFG.get('timezone', 'America/Chicago'))
    earliest = now.astimezone(tz) + datetime.timedelta(minutes=int(CFG.get('min_lead_minutes', 10)))
    out = []
    for off in range(0, 15):
        day = (now.astimezone(tz) + datetime.timedelta(days=off)).date()
        for t in CFG['slots'].get(platform, []):
            h, m = [int(x) for x in t.split(':')]
            s = datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=tz)
            if s >= earliest:
                out.append(s.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'))
    return [s for s in sorted(out) if s not in taken]

def video_url(tag):
    try:
        for v in json.loads((B / 'data/scenes/videos.json').read_text()):
            if v.get('tag') == tag and v.get('video', ''): return v['video']  # prefer stored URL (may be gh-pages for large files jsDelivr blocks at 20 MB)
    except (OSError, ValueError): pass
    return video_url_default(tag)

def andrew_ok(tag):
    """2026-12-20 6:25 PM CT owner: the spray can Reel went out in Bella (booked Dec 19 with the Bella file). A How It Ticks
    3D film (source release ht3d-*) is booked only when videos.json marks its current file voice "andrew"; the re-voice
    delivery sets that only after publish/ht3d_voice_gate.py measured the file (Andrew about 119 to 123 Hz, Bella 190+)."""
    try:
        for v in json.loads((B / 'data/scenes/videos.json').read_text()):
            if v.get('tag') == tag:
                return not str(v.get('source_release', '')).startswith('ht3d-') or v.get('voice') == 'andrew'
    except (OSError, ValueError): return False
    return True

def platforms_for(item):
    """Compilations (ce-long-* tag) are excluded from Buffer: too long for Shorts/Reels; needs direct YT API."""
    if str(item.get('tag', '')).startswith('ce-long-'):
        return []
    return list(CHANNELS.keys())
def video_url_default(tag):   # public, direct mp4 (Buffer must fetch it): jsDelivr copy on gh-pages (made at build time)
    return 'https://cdn.jsdelivr.net/gh/zerenaod-ux/content-engine@gh-pages/videos/%s.mp4' % tag

def readable_pages_alternative(url):
    match=re.fullmatch(r'https://cdn\\.jsdelivr\\.net/gh/zerenaod-ux/content-engine@[^/]+/videos/(ce-[a-zA-Z0-9-]+\\.mp4)',str(url))
    if not match:return None
    alternate='https://zerenaod-ux.github.io/content-engine/videos/'+match.group(1)
    try:
        with urllib.request.urlopen(urllib.request.Request(alternate,method='HEAD'),timeout=20) as response:
            if response.status==200 and response.headers.get('Content-Type','').split(';')[0]=='video/mp4':
                return alternate
    except (OSError,ValueError):pass
    return None

KIDS_TAG = re.compile(r'^ce-\d{8}-\d{4}-(geary|eri)')   # 2026-12-15: Eri-Doodles review videos (ce-...-eriep001) never post here either
OWN_CHANNELS = ('geary-town', 'eri-doodles')   # channels with their own review and posting (Geary Town, Eri-Doodles)


def kids_tags():
    """Tags of kids-channel videos (videos.json "channel": "geary-town"). They are NEVER posted by How It Ticks publishing:
    Geary Town has its own publisher (shelfmade-dashboard kids_engine/publish.py), OFF until its own Buffer channel exists."""
    try:
        return {x['tag'] for x in json.loads((B / 'data' / 'scenes' / 'videos.json').read_text()) if x.get('channel') in OWN_CHANNELS}
    except Exception:
        return set()


def no_post_tags():
    """Owner 2026-12-15: STYLE TEST videos (videos.json "no_post": true) are for review only. Approving one files it under
    Saved like any card, but no publisher ever books it (Buffer here, the YouTube API in shelfmade-dashboard tools/yt_ht.py)."""
    try:
        return {x['tag'] for x in json.loads((B / 'data' / 'scenes' / 'videos.json').read_text()) if x.get('no_post')}
    except Exception:
        return set()


def never_post(item, kids=None, held=None):
    """True for kids videos and STYLE TEST videos: they never post on the How It Ticks channels."""
    return is_kids(item, kids) or str(item.get('tag') or '') in (no_post_tags() if held is None else held)


def is_kids(item, kids=None):
    tag = str(item.get('tag') or '')
    return bool(KIDS_TAG.match(tag)) or item.get('channel') in OWN_CHANNELS or tag in (kids_tags() if kids is None else kids)


def create_approved_post(inp):
    if '-geary' in json.dumps(inp.get('assets') or '') or '-eri' in json.dumps(inp.get('assets') or ''):
        raise SystemExit('Refused: a Geary Town or Eri-Doodles video never posts to the How It Ticks channels.')
    # Retry only an explicit media-fetch rejection, which confirms no post exists.
    # Never retry an ambiguous transport failure or a successful creation.
    query='mutation($input:CreatePostInput!){createPost(input:$input){... on PostActionSuccess{post{id status dueAt}} ... on MutationError{message}}}'
    for attempt in range(3):
        response=api(query,{'input':inp})
        result=((response.get('data') or {}).get('createPost') or {})
        if result.get('post'):return response
        message=str(result.get('message','')).lower()
        if 'video could not be read from its url' not in message or attempt==2:return response
        if attempt==0:
            assets=inp.get('assets') or []
            original=((assets[0].get('video') or {}).get('url','') if assets and isinstance(assets[0],dict) else '')
            alternate=readable_pages_alternative(original)
            if alternate:
                inp=json.loads(json.dumps(inp));inp['assets'][0]['video']['url']=alternate
        print('Media fetch refused; retrying only this uncreated approved post without rescheduling other platforms.')
        time.sleep(8*(attempt+1))
    return response

def three_d_tags():
    """Owner 2026-12-14: post 3D How It Ticks videos first; older 2D videos only when no approved 3D video is waiting.
    A video is 3D when its review entry's topic_key ends in '-3d' (data/scenes/videos.json)."""
    try:
        return {x['tag'] for x in json.loads((B / 'data' / 'scenes' / 'videos.json').read_text())
                if str(x.get('topic_key') or '').endswith('-3d')}
    except Exception:
        return set()

def only_3d_filter(approved):
    """Owner 2026-12-16 5:45 AM CT: post ONLY the new realistic 3D How It Ticks videos for now (2 a day per platform);
    older automatic-look videos stay approved but unposted while posting-slots.json "only_3d" is true."""
    if not CFG.get('only_3d'):
        return approved
    t = three_d_tags()
    return [i for i in approved if i.get('tag') in t]

def newest_waiting(approved,state,platform,three_d=None):
    # Existing scheduled/published entries are never canceled or re-queued.
    three_d = three_d_tags() if three_d is None else three_d
    return sorted((item for item in approved if item['tag']+'/'+platform not in state.get('done',{})),
        key=lambda item:(item['tag'] in three_d,item.get('reviewed_at',''),item['tag']),reverse=True)

def main():
    if not CFG.get('enabled', True):
        print('posting disabled in posting-slots.json'); return
    idx = load(B / 'data/scenes/review/index.json', {'items': []})
    kids = kids_tags()
    held = no_post_tags()
    approved = only_3d_filter([i for i in idx.get('items', []) if i.get('folder') == 'saved' and not never_post(i, kids, held)])   # kids and style tests never post here; only 3D while the owner rule stands
    state = load(STATE, {'done': {}})
    now = datetime.datetime.now(datetime.timezone.utc)
    held = {p: [] for p in CHANNELS}
    if TOKEN:
        orgs = ((api('{account{organizations{id}}}').get('data') or {}).get('account') or {}).get('organizations') or []
        org = orgs[0]['id'] if orgs else ''
        res = api('query($i:PostsInput!){posts(first:100,input:$i){edges{node{channelService dueAt status}}}}',
                  {'i': {'organizationId': org, 'filter': {'channelIds': list(CHANNELS.values()), 'status': ['scheduled', 'sending']}}})
        if res.get('errors') and not res.get('data'):
            print('Buffer read failed:', json.dumps(res)[:300]); sys.exit(1)
        for e in ((res.get('data') or {}).get('posts') or {}).get('edges', []):
            n = e['node']
            if n['channelService'] in held and n.get('dueAt'):
                held[n['channelService']].append(n['dueAt'][:19] + '.000Z')
    else:
        print('No BUFFER_TOKEN: planning without Buffer data.')
    cap = int(CFG.get('buffer_queue_limit', 6))
    plan = []
    for plat in CHANNELS:
        taken = set(held[plat]); room = max(0, cap - len(held[plat]))
        waiting = [i for i in newest_waiting(approved,state,plat) if plat in platforms_for(i)]
        for item in waiting[:room]:
            slots = free_slots(plat, taken, now)
            if not slots: break
            taken.add(slots[0]); plan.append((plat, item, slots[0]))
    print('%s: approved %d | Buffer holds %s | would schedule %d' % ('LIVE' if LIVE else 'DRY-RUN', len(approved), {k: len(v) for k, v in held.items()}, len(plan)))
    creates = 0; failed = []
    for plat, item, due in plan:
        title = item.get('title') or ''
        if not andrew_ok(item['tag']):
            print('    SKIPPED (owner 2026-12-20: How It Ticks posts only in the Andrew voice; this file is not marked andrew):', item['tag']); continue
        if not title_ok(title) and title_ok(repair_title(title)):
            print('    title repaired:', title, '->', repair_title(title)); title = repair_title(title)
        if not title_ok(title):
            print('    SKIPPED (title breaks the title rule):', title); continue
        if title_plain(title): print('    NOTE plain title, use a curiosity title next time:', title)
        print('  ', plat, due, title[:50])
        if not LIVE or creates >= MAX_CREATES: continue
        meta = {'youtube': {'title': title[:100], 'privacy': 'public', 'madeForKids': False, 'notifySubscribers': True, 'categoryId': '27'},
                'instagram': {'type': 'reel', 'shouldShareToFeed': True}, 'tiktok': {'title': title[:90]}}[plat]
        inp = {'channelId': CHANNELS[plat], 'text': title + '\n\n' + TAGS, 'schedulingType': 'automatic', 'mode': 'customScheduled', 'needsApproval': False,
               'saveToDraft': False, 'assets': [{'video': {'url': video_url(item['tag']), 'metadata': {'thumbnailOffset': 1000}}}], 'metadata': {plat: meta}, 'dueAt': due}
        r = create_approved_post(inp)
        cp = ((r.get('data') or {}).get('createPost') or {}); creates += 1
        if cp.get('post'):
            state['done']['%s/%s' % (item['tag'], plat)] = {'remote': cp['post']['id'], 'due': due, 'at': now.isoformat(timespec='seconds')}
            STATE.parent.mkdir(exist_ok=True); STATE.write_text(json.dumps(state, indent=1)); print('    sent', cp['post']['id'])
        else:
            print('    NOT sent:', json.dumps(r)[:200]); failed.append(plat)
            if 'limit' in json.dumps(r).lower() or 'allowance' in json.dumps(r).lower(): break

    if failed:raise RuntimeError('Publishing incomplete for: '+', '.join(sorted(set(failed)))+'; successful bookings are retained and must not be duplicated')

if __name__ == '__main__':
    main()


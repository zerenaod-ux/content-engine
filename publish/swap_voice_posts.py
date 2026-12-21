"""Swap booked How It Ticks Buffer posts (Instagram, TikTok) to the current Andrew file, SAME slot (owner 2026-12-20 6:25 PM CT).

Why: the spray can Reel went out on Instagram in Bella. Its Buffer post was booked 2026-12-19 20:40 UTC with the Bella
file (Buffer keeps the file it was given), and the Andrew switch on Dec 20 only swapped YouTube.

For each state key tag/platform in KEYS:
  1. the CURRENT file for the tag (data/scenes/videos.json) must pass publish/ht3d_voice_gate.py (Andrew, no question
     opener), read with the timeline of its source release; if it does not, the old post is CANCELLED and not rebooked
     (owner: always Andrew; better no post than a Bella post) and the key goes to cancelled_for_voice with why;
  2. otherwise the old Buffer post is deleted and a new one is created on the same channel, same dueAt, same title,
     with the Andrew file; the old record goes to state 'cancelled_for_voice' (kept, never deleted), the new one to 'done'.
Env: KEYS='tag/platform,...', BUFFER_TOKEN, posting switch on.
"""
import json, os, sys, tempfile, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); sys.path.insert(0, str(Path(__file__).resolve().parent))
import ce_publisher as P
from ht3d_voice_gate import check as voice_gate

if not P.LIVE: raise SystemExit('Posting switch is off; nothing changed.')
VIDEOS = {v['tag']: v for v in json.loads((P.B / 'data/scenes/videos.json').read_text())}
IDX = {i['tag']: i for i in P.load(P.B / 'data/scenes/review/index.json', {'items': []}).get('items', []) if i.get('tag')}
state = json.loads(P.STATE.read_text())


def fetch(url, dest):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'swap-voice-posts'}), timeout=300) as r:
        dest.write_bytes(r.read())


def gate(tag):
    v = VIDEOS.get(tag) or {}
    rel = v.get('source_release')
    if not rel: return 'no source release recorded'
    r = json.loads(P_gh('api', 'repos/zerenaod-ux/shelfmade-dashboard/releases/tags/' + rel))
    tl = next((a for a in r.get('assets', []) if a['name'] == 'timeline.json'), None)
    if not tl: return 'release %s has no timeline.json' % rel
    d = Path(tempfile.mkdtemp()); fetch(v['video'], d / 'film.mp4'); fetch(tl['browser_download_url'], d / 'timeline.json')
    return voice_gate(d / 'film.mp4', d / 'timeline.json')


def P_gh(*a):
    import subprocess
    return subprocess.run(['gh', *a], capture_output=True, text=True, check=True).stdout


for k in [x.strip() for x in os.environ.get('KEYS', '').split(',') if x.strip()]:
    old = state['done'].get(k)
    if not old or not old.get('remote'): print('not booked:', k); continue
    tag, plat = k.rsplit('/', 1)
    problem = gate(tag)
    r = P.api('mutation($i:DeletePostInput!){deletePost(input:$i){... on DeletePostSuccess{id} ... on MutationError{message}}}', {'i': {'id': old['remote']}})
    if (r.get('data') or {}).get('deletePost', {}).get('id') != old['remote']:
        print('NOT cancelled (left as is):', k, json.dumps(r)[:200]); continue
    old = dict(state['done'].pop(k)); old['why'] = 'booked with a non-Andrew file; owner 2026-12-20 6:25 PM CT: always Andrew'
    state.setdefault('cancelled_for_voice', {})[k] = old
    if problem:
        print('CANCELLED, NOT rebooked (current file fails the voice gate: %s):' % problem, k)
        P.STATE.write_text(json.dumps(state, indent=1)); continue
    title = (IDX.get(tag) or {}).get('title') or VIDEOS.get(tag, {}).get('title') or ''
    if not P.title_ok(title) and P.title_ok(P.repair_title(title)): title = P.repair_title(title)
    meta = {'instagram': {'type': 'reel', 'shouldShareToFeed': True}, 'tiktok': {'title': title[:90]},
            'youtube': {'title': title[:100], 'privacy': 'public', 'madeForKids': False, 'notifySubscribers': True, 'categoryId': '27'}}[plat]
    inp = {'channelId': P.CHANNELS[plat], 'text': title + '\n\n' + P.TAGS, 'schedulingType': 'automatic', 'mode': 'customScheduled',
           'needsApproval': False, 'saveToDraft': False, 'assets': [{'video': {'url': VIDEOS[tag]['video'], 'metadata': {'thumbnailOffset': 1000}}}],
           'metadata': {plat: meta}, 'dueAt': old['due']}
    cp = ((P.create_approved_post(inp).get('data') or {}).get('createPost') or {})
    if cp.get('post'):
        state['done'][k] = {'remote': cp['post']['id'], 'due': old['due'], 'at': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(timespec='seconds'),
                            'voice': 'andrew', 'replaces': old['remote']}
        print('SWAPPED', k, old['due'], '->', cp['post']['id'], cp['post'].get('status'), cp['post'].get('dueAt'))
    else:
        print('CANCELLED, rebook FAILED:', k, json.dumps(cp)[:200])
    P.STATE.write_text(json.dumps(state, indent=1))

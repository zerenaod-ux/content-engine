"""Re-title booked Buffer posts by state key (e.g. ce-20261214-1637-toaster/tiktok). Env KEYS='k1,k2'.
Buffer has no caption edit here, so for each key: book a NEW post with the current title from the review index,
same platform and same due time, and only if that worked delete the old post. state.json 'done' gets the new id.
Made 2026-12-15 for the curiosity-title switch (docs/HT3D.md, title rule)."""
import json, os
import ce_publisher as P
if not P.LIVE: raise SystemExit('Posting switch is off; nothing changed.')
state = json.loads(P.STATE.read_text())
idx = json.loads(open('data/scenes/review/index.json').read())
titles = {i['tag']: i.get('title') for i in idx['items']}
bad = 0
for k in [x for x in os.environ.get('KEYS', '').split(',') if x]:
    v = state['done'].get(k)
    if not v or not v.get('remote'): print('not booked:', k); continue
    tag, plat = k.rsplit('/', 1)
    title = titles.get(tag) or ''
    if not P.title_ok(title): title = P.repair_title(title)
    if not P.title_ok(title): print('SKIP, title breaks rule:', k, title); bad += 1; continue
    meta = {'instagram': {'type': 'reel', 'shouldShareToFeed': True}, 'tiktok': {'title': title[:90]}}[plat]
    inp = {'channelId': P.CHANNELS[plat], 'text': title + '\n\n' + P.TAGS, 'schedulingType': 'automatic', 'mode': 'customScheduled',
           'needsApproval': False, 'saveToDraft': False,
           'assets': [{'video': {'url': P.video_url(tag), 'metadata': {'thumbnailOffset': 1000}}}], 'metadata': {plat: meta}, 'dueAt': v['due']}
    r = P.create_approved_post(inp)
    cp = ((r.get('data') or {}).get('createPost') or {})
    if not cp.get('post'): print('NOT re-booked (old post kept):', k, json.dumps(r)[:200]); bad += 1; continue
    new = cp['post']['id']
    d = P.api('mutation($i:DeletePostInput!){deletePost(input:$i){... on DeletePostSuccess{id} ... on MutationError{message}}}', {'i': {'id': v['remote']}})
    gone = (d.get('data') or {}).get('deletePost', {}).get('id') == v['remote']
    state['done'][k] = {'remote': new, 'due': v['due'], 'at': v.get('at'), 'retitled': title, 'old_remote': v['remote']}
    P.STATE.write_text(json.dumps(state, indent=1))
    print('re-titled', k, '->', new, title, '' if gone else '| WARNING old post %s NOT deleted: %s' % (v['remote'], json.dumps(d)[:150]))
    if not gone: bad += 1
if bad: raise SystemExit('%d key(s) need a look' % bad)

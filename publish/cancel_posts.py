"""Take booked posts back out of Buffer by state key (e.g. ce-20261214-0942/youtube). Env KEYS='k1,k2'. The key moves from
"done" to "moved_to_api" in publish/state.json so the Buffer publisher never books it again (YouTube via the API, 2026-12-15)."""
import json, os
import ce_publisher as P
if not P.LIVE: raise SystemExit('Posting switch is off; nothing changed.')
state = json.loads(P.STATE.read_text())
for k in [x for x in os.environ.get('KEYS', '').split(',') if x]:
    v = state['done'].get(k)
    if not v or not v.get('remote'): print('not booked:', k); continue
    r = P.api('mutation($i:DeletePostInput!){deletePost(input:$i){... on DeletePostSuccess{id} ... on MutationError{message}}}', {'i': {'id': v['remote']}})
    ok = (r.get('data') or {}).get('deletePost', {}).get('id') == v['remote']
    if ok: state.setdefault('moved_to_api', {})[k] = state['done'].pop(k)
    print('cancelled' if ok else 'NOT cancelled', k, '' if ok else json.dumps(r)[:200])
P.STATE.write_text(json.dumps(state, indent=1))

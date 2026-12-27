"""2026-12-27 (hand-off build 2): films the How It Ticks writer wrote and whose look check PASSED go into the render
queue by themselves. The writer lives in shelfmade-dashboard (systems/howitticks/stations/script/writer.py) and keeps
data/howitticks/written.json there; this repo owns the queue (data/scenes/ht3d-cpu-queue.json), so it pulls.
Run by ht3d-cpu-deliver before the delivery. Adds a film once; never removes or reorders anything.
    python publish/ht3d_queue_written.py            reads the record from shelfmade-dashboard master
    python publish/ht3d_queue_written.py FILE       reads a local copy (tests)
"""
import datetime, json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / 'data' / 'scenes' / 'ht3d-cpu-queue.json'
SOURCE = 'https://raw.githubusercontent.com/zerenaod-ux/shelfmade-dashboard/master/data/howitticks/written.json'


def add(queue, written, now=None):
    """Append every look_passed film that is not in the queue yet. Returns the topics added."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    have = {f.get('topic') for f in queue.get('films', [])}; added = []
    for i, f in enumerate(written.get('films', [])):
        t = f.get('topic')
        if f.get('state') != 'look_passed' or not t or t in have or not re.fullmatch(r'[a-z][a-z0-9_]{1,40}', t) or not f.get('title'): continue
        slug = t.replace('_', '')
        queue.setdefault('films', []).append({
            'topic': t, 'tag': 'ce-%s-%s' % ((now + datetime.timedelta(minutes=i)).strftime('%Y%m%d-%H%M'), slug), 'title': str(f['title'])[:90], 'topic_key': t.replace('_', '-') + '-3d',
            'batch': 'written by the system (shelfmade-dashboard writer.py), look check run %s passed' % f.get('look_run'), 'written_at': f.get('at')})
        have.add(t); added.append(t)
    return added


if __name__ == '__main__':
    try: written = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else json.loads(urllib.request.urlopen(SOURCE, timeout=30).read())
    except Exception as e: print('written films not read (%s): nothing queued this time' % str(e)[:80]); sys.exit(0)
    q = json.loads(QUEUE.read_text()); new = add(q, written)
    if new: QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False) + '\n')
    print('QUEUED FROM THE WRITER:', ', '.join(new) if new else 'nothing new')

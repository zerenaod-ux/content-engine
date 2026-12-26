"""Geary Town (kids channel) delivery, owner 2026-12-14: move each finished episode from shelfmade-dashboard
(kids-film-gpu / kids-film-cpu releases "kids-<episode>-...") to the review app.

For each new release:
  1. checks: the episode covers at least 97% of its timeline and has sound; the Shorts exist;
  2. copy the episode and its Shorts to gh-pages videos/ (GitHub Pages, no 20 MB jsDelivr limit);
  3. add a videos.json entry with "channel": "geary-town" (How It Ticks publishing never posts these) and open a
     review card with labels scene-review + kids + checks-ok. The autopilot never approves kids cards: Naod approves.
  4. remember the release in data/scenes/kids-queue.json so it is delivered once.
Approved kids videos are posted only by publish/kids_publisher.py, to the Geary Town YouTube channel, made for kids.
Usage (in the workflow): python publish/kids_deliver.py <gh-pages checkout dir>"""
import datetime, json, os, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / 'data' / 'scenes' / 'kids-queue.json'
VIDEOS = ROOT / 'data' / 'scenes' / 'videos.json'
# 2026-12-16 repo split: geary-town (private) runs this with KIDS_SRC=zerenaod-ux/geary-town, SRC_TOKEN = its own token
# (reads its private releases) and GH_TOKEN = CE_DELIVERY_TOKEN (writes content-engine only). KIDS_TEST=1: prove the path
# (video to gh-pages, card opened then closed at once), no videos.json entry.
SRC = os.environ.get('KIDS_SRC') or 'zerenaod-ux/shelfmade-dashboard'
SRC_TOKEN = os.environ.get('SRC_TOKEN') or ''
TEST = os.environ.get('KIDS_TEST') == '1'
PAGES_URL = 'https://zerenaod-ux.github.io/content-engine/videos/'
REL = re.compile(r'^kids-(ep\d{3})-(gpu-)?\d+$')


def gh(*args):
    return subprocess.run(['gh', *args], check=True, capture_output=True, text=True).stdout


def probe(path, entry):
    return subprocess.run(['ffprobe', '-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', str(path)],
                          capture_output=True, text=True).stdout.strip().splitlines()


def src_api(path):
    env = dict(os.environ, GH_TOKEN=SRC_TOKEN) if SRC_TOKEN else None
    return subprocess.run(['gh', 'api', path], check=True, capture_output=True, text=True, env=env).stdout


def download(asset, dest):
    if SRC_TOKEN:   # private source repo: API download with its own token
        req = urllib.request.Request(asset['url'], headers={'User-Agent': 'kids-deliver', 'Accept': 'application/octet-stream',
                                                            'Authorization': 'Bearer ' + SRC_TOKEN})
    else:
        req = urllib.request.Request(asset['browser_download_url'], headers={'User-Agent': 'kids-deliver'})
    with urllib.request.urlopen(req, timeout=600) as r, open(dest, 'wb') as f:
        f.write(r.read())


def short_titles(tl, n):
    """2026-12-16: standalone Short titles from each part's own lines (geary-town kids_engine/shorts.part_titles). The
    geary-town delivery job checks that repo out and sets KIDS_ENGINE_DIR; elsewhere this returns nothing (old titles)."""
    d = os.environ.get('KIDS_ENGINE_DIR')
    if not d: return None
    try:
        sys.path.insert(0, d); import shorts as _s
        t = _s.part_titles(tl)
        return t if len(t) == n else None
    except Exception as e:
        print('short titles skipped:', e); return None


def check(mp4, need):
    dur = float((probe(mp4, 'format=duration') or ['0'])[0])
    if dur < 0.97 * need: return dur, f'episode is {dur:.1f} s of {need:.1f} s (a render chunk is missing)'
    if not any(x == 'audio' for x in probe(mp4, 'stream=codec_type')): return dur, 'no sound track'
    return dur, None


def main(pages, now=None):
    pages = Path(pages)
    queue = json.loads(QUEUE.read_text()) if QUEUE.is_file() else {'done': {}}
    videos = json.loads(VIDEOS.read_text())
    rels = json.loads(src_api(f'repos/{SRC}/releases?per_page=100'))
    only = os.environ.get('KIDS_ONLY')   # deliver just this release tag
    for r in reversed(rels):   # oldest first
        m = REL.match(r['tag_name'])
        if not m or r['tag_name'] in queue['done'] or (only and r['tag_name'] != only): continue
        ep = m.group(1); assets = {a['name']: a for a in r['assets']}
        if f'{ep}.mp4' not in assets or 'timeline.json' not in assets: continue
        tmp = Path(tempfile.mkdtemp()); mp4, tl = tmp / f'{ep}.mp4', tmp / 'timeline.json'
        download(assets[f'{ep}.mp4'], mp4); download(assets['timeline.json'], tl)
        t = json.loads(tl.read_text()); dur, problem = check(mp4, float(t['seconds']))
        # 2026-12-26: GitHub refuses a file over 100 MB on gh-pages. ep008's first film was 109.75 MB; the push failed, the job crashed and
        # tried again every run, in front of every later film. Now such a film is recorded as a problem and the queue moves on.
        if not problem and mp4.stat().st_size > 98 * 1048576: problem = 'the film is %.1f MB; the review site takes at most 100 MB' % (mp4.stat().st_size / 1048576)
        if problem:
            queue['done'][r['tag_name']] = {'problem': problem}; save(videos, queue, f'kids deliver: {r["tag_name"]} failed checks')
            print(r['tag_name'], 'NOT delivered:', problem); continue
        stamp = (now or datetime.datetime.now(ZoneInfo('America/Chicago'))).strftime('%Y%m%d-%H%M')
        tag = f'ce-{stamp}-geary{ep}'
        (pages / 'videos').mkdir(exist_ok=True)
        files = [(mp4, f'{tag}.mp4')]
        for name in sorted(assets):
            s = re.match(rf'^{ep}-(short\d+)\.mp4$', name)
            if s:
                p = tmp / name; download(assets[name], p); files.append((p, f'{tag}-{s.group(1)}.mp4'))
        for src, name in files:
            subprocess.run(['cp', str(src), str(pages / 'videos' / name)], check=True)
            subprocess.run(['git', 'add', f'videos/{name}'], check=True, cwd=pages)
        subprocess.run(['git', 'commit', '-qm', f'review video: {tag} (Geary Town {ep})'], check=True, cwd=pages)
        for _ in range(5):
            if subprocess.run(['git', 'pull', '-q', '--rebase', 'origin', 'gh-pages'], cwd=pages).returncode == 0 and \
               subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:gh-pages'], cwd=pages).returncode == 0: break
        else: raise SystemExit('could not push gh-pages')
        url = PAGES_URL + f'{tag}.mp4'; shorts = [PAGES_URL + n for _, n in files[1:]]
        if TEST:
            issue = json.loads(gh('api', 'repos/zerenaod-ux/content-engine/issues', '-f', f'title=REPO TEST (ignore): Geary Town delivery from {SRC}',
                                  '-f', f'body=Automatic test of the geary-town to review-app path. Video: {url}. Closed at once.'))
            gh('api', '-X', 'PATCH', f"repos/zerenaod-ux/content-engine/issues/{issue['number']}", '-f', 'state=closed')
            queue['done'][r['tag_name']] = {'test': True, 'issue': issue['number'], 'video': url}
            save(videos, queue, f'kids deliver: repo test {r["tag_name"]}'); print('TEST OK', r['tag_name'], url, 'issue', issue['number']); continue
        st = short_titles(t, len(shorts))
        videos.append({'date': tag[3:7] + '-' + tag[7:9] + '-' + tag[9:11], 'tag': tag, 'title': t.get('title', ep),
                       'video': url, 'shorts': shorts, 'topic': 'Geary Town kids episode: ' + (t.get('badge') or ''),
                       'topic_key': 'geary-' + ep, 'channel': 'geary-town', 'generation_origin': 'claude-3d-blender',
                       'production_evidence': None, 'seconds': round(dur, 1), 'source_release': r['tag_name'],
                       **({'short_titles': st} if st else {})})
        body = (f"Geary Town kids episode ({ep}, {dur:.0f} s, 1080p) plus {len(shorts)} vertical Shorts. 3D (Blender), "
                f"release {r['tag_name']}.\n\nWatch: {url}\n" + ''.join(f'Short: {s}\n' for s in shorts) +
                f"\nSaved in the Geary Town review list: {tag}. Approve sends the episode and its Shorts to the Geary Town "
                "YouTube channel only (made for kids, Education), on the kids schedule. Skip holds it.\n\nChecks: ok\n")
        subprocess.run(['gh', 'api', 'repos/zerenaod-ux/content-engine/labels', '-f', 'name=kids', '-f', 'color=ff8a1f',
                        '-f', 'description=Geary Town kids channel'], capture_output=True)
        issue = json.loads(gh('api', 'repos/zerenaod-ux/content-engine/issues', '-f', f"title=Geary Town: {t.get('title', ep)}",
                              '-f', f'body={body}', '-f', 'labels[]=scene-review', '-f', 'labels[]=kids', '-f', 'labels[]=checks-ok'))
        queue['done'][r['tag_name']] = {'tag': tag, 'issue': issue['number'], 'video': url, 'shorts': shorts}
        save(videos, queue, f'review: {tag} (Geary Town {ep})')   # right away, so a rerun never opens a second card
        print(r['tag_name'], 'delivered as', tag, 'issue', issue['number'])


def save(videos, queue, msg):
    VIDEOS.write_text(json.dumps(videos, indent=1, ensure_ascii=False) + '\n')
    QUEUE.write_text(json.dumps(queue, indent=1, ensure_ascii=False) + '\n')
    if os.environ.get('GITHUB_ACTIONS') != 'true': return
    subprocess.run(['git', 'add', str(VIDEOS.relative_to(ROOT)), str(QUEUE.relative_to(ROOT))], check=True, cwd=ROOT)
    if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode == 0: return
    subprocess.run(['git', 'commit', '-qm', msg], check=True, cwd=ROOT)
    for _ in range(5):
        if subprocess.run(['git', 'pull', '-q', '--rebase', '--autostash', 'origin', 'main'], cwd=ROOT).returncode == 0 and \
           subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:main'], cwd=ROOT).returncode == 0: return
    raise SystemExit('could not push videos.json / kids queue')


if __name__ == '__main__':
    main(sys.argv[1])

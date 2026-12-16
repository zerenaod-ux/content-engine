"""Deliver How It Ticks 3D films rendered on free GitHub CPU runners (shelfmade-dashboard ht3d-film-cpu) to the
owner's review app. Owner yes 2026-12-14 (Modal credit ran out); runs on a schedule so finished films reach the app
without anyone waiting.

For each topic in data/scenes/ht3d-cpu-queue.json that is not delivered yet:
  1. find the newest shelfmade-dashboard release "ht3d-<topic>-<run>" titled "(CPU)" with <topic>-3d.mp4;
  2. checks: the film covers at least 97% of the timeline, has sound, and is 40 to 62 seconds;
  3. copy it to gh-pages videos/<tag>.mp4 (phone-safe copy), add the videos.json entry (topic_key ends in -3d so
     the publisher posts it first), and open a scene-review card (labels scene-review + checks-ok only; the owner
     approves himself).
Usage (in the workflow): python publish/ht3d_cpu_deliver.py <gh-pages checkout dir>"""
import json, os, subprocess, sys, tempfile, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / 'data' / 'scenes' / 'ht3d-cpu-queue.json'
VIDEOS = ROOT / 'data' / 'scenes' / 'videos.json'
SRC = 'zerenaod-ux/shelfmade-dashboard'


def gh(*args, inp=None):
    return subprocess.run(['gh', *args], check=True, capture_output=True, text=True, input=inp).stdout


def probe(path, entry):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', str(path)],
                         capture_output=True, text=True).stdout.strip().splitlines()
    return out


def find_release(topic):
    rels = json.loads(gh('api', f'repos/{SRC}/releases?per_page=100'))
    for r in rels:   # newest first
        if r['tag_name'].startswith(f'ht3d-{topic}-') and '(CPU)' in (r.get('name') or ''):
            assets = {a['name']: a for a in r['assets']}
            if f'{topic}-3d.mp4' in assets and 'timeline.json' in assets:
                return r, assets
    return None, None


def download(asset, dest):
    req = urllib.request.Request(asset['browser_download_url'], headers={'User-Agent': 'ht3d-cpu-deliver'})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, 'wb') as f:
        f.write(r.read())


def main(pages):
    pages = Path(pages)
    queue = json.loads(QUEUE.read_text())
    videos = json.loads(VIDEOS.read_text())
    changed = False
    for item in queue['films']:
        if item.get('delivered'):
            continue
        rel, assets = find_release(item['topic'])
        if not rel:
            print(f"{item['topic']}: not rendered yet"); continue
        if item.get('checked_release') == rel['tag_name'] and item.get('problem'):
            print(f"{item['topic']}: {rel['tag_name']} failed checks before: {item['problem']}"); continue
        tmp = Path(tempfile.mkdtemp())
        mp4, tl = tmp / 'film.mp4', tmp / 'timeline.json'
        download(assets[f"{item['topic']}-3d.mp4"], mp4); download(assets['timeline.json'], tl)
        need = float(json.loads(tl.read_text())['seconds'])
        dur = float((probe(mp4, 'format=duration') or ['0'])[0])
        has_audio = any(x == 'audio' for x in probe(mp4, 'stream=codec_type'))
        problem = None
        if dur < 0.97 * need:
            problem = f'film is {dur:.1f} s of {need:.1f} s (a render chunk is missing)'
        elif not has_audio:
            problem = 'no sound track'
        elif not (40 <= dur <= 92 if item.get('style_test') else 40 <= dur <= 62):   # style tests may run 60 to 90 s
            problem = f'length {dur:.1f} s is outside the allowed length'
        item['checked_release'] = rel['tag_name']
        if problem:
            item['problem'] = problem; changed = True   # a newer release of the same topic is checked again
            print(f"{item['topic']}: NOT delivered, {problem}"); continue
        tag = item['tag']
        target = pages / 'videos' / f'{tag}.mp4'
        subprocess.run([sys.executable, '-m', 'studio_lib.phone_media', str(mp4), str(target)], check=True, cwd=ROOT)
        subprocess.run(['git', 'add', f'videos/{tag}.mp4'], check=True, cwd=pages)
        subprocess.run(['git', 'commit', '-qm', f'review video: {tag} ({item["topic"]} 3D, CPU)'], check=True, cwd=pages)
        subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:gh-pages'], check=True, cwd=pages)
        sha = subprocess.run(['git', 'rev-parse', 'HEAD'], check=True, capture_output=True, text=True, cwd=pages).stdout.strip()
        url = f'https://cdn.jsdelivr.net/gh/zerenaod-ux/content-engine@{sha}/videos/{tag}.mp4'
        if not any(v.get('tag') == tag for v in videos):
            videos.append({'date': tag[3:7] + '-' + tag[7:9] + '-' + tag[9:11], 'tag': tag, 'title': item['title'],
                           'video': url, 'topic': f"{item['title']} (3D)", 'topic_key': item['topic_key'],
                           'generation_origin': 'claude-3d-blender-cpu', 'production_evidence': None,
                           'sound': 'each part its own sound + title badge, no subtitles (free CPU render)',
                           'gpu_seconds': 0, 'source_release': rel['tag_name']})
            if item.get('style_test'):   # owner 2026-12-15: review only, approving it never posts or schedules it
                videos[-1].update(no_post=True, style_test=item['style_test'],
                                  sound='each part its own sound + word-by-word captions (style test, free CPU render)')
        st = item.get('style_test')
        body = (f"STYLE TEST ({st}). Review only: approving this card files it under Saved but it is NEVER posted or scheduled "
                "(videos.json no_post).\n\n" if st else '') + (f"How It Ticks video (4th system, NOT posted). 3D (Blender), rendered free on GitHub CPU ({rel['tag_name']}), "
                f"{dur:.0f} s.\n\nWatch: {url}\n\nSaved in the How It Ticks folder: {tag}. Approve in the app to file it "
                "under Saved, or Skip to hold it under Delete. Nothing is posted or deleted.\n\nChecks: ok\n")
        issue = json.loads(gh(*(['api', 'repos/zerenaod-ux/content-engine/issues', '-f', f"title={'STYLE TEST, ' if st else ''}How It Ticks: {item['title']} ⚙️",
                              '-f', f'body={body}', '-f', 'labels[]=scene-review', '-f', 'labels[]=checks-ok']
                              + (['-f', 'labels[]=style-test'] if st else []))))
        item.update(delivered=True, issue=issue['number'], video=url, seconds=round(dur, 1), problem=None)
        save(videos, queue, f'review: {tag} ({item["topic"]} 3D, CPU)')   # right away, so a rerun never opens a second card
        print(f"{item['topic']}: delivered as {tag}, issue #{issue['number']}")
    if changed:
        save(videos, queue, 'ht3d cpu deliver: check results')
    return changed


def save(videos, queue, msg):
    VIDEOS.write_text(json.dumps(videos, indent=1, ensure_ascii=False) + '\n')
    QUEUE.write_text(json.dumps(queue, indent=1, ensure_ascii=False) + '\n')
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        return
    subprocess.run(['git', 'add', str(VIDEOS.relative_to(ROOT)), str(QUEUE.relative_to(ROOT))], check=True, cwd=ROOT)
    if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode == 0:
        return
    subprocess.run(['git', 'commit', '-qm', msg], check=True, cwd=ROOT)
    for _ in range(5):
        if subprocess.run(['git', 'pull', '-q', '--rebase', '--autostash', 'origin', 'main'], cwd=ROOT).returncode == 0 and \
           subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:main'], cwd=ROOT).returncode == 0:
            return
    raise SystemExit('could not push videos.json / queue')


if __name__ == '__main__':
    main(sys.argv[1])

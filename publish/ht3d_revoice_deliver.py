"""2026-12-19 (owner: Bella voice permanent, "do them all"): put the re-voiced How It Ticks 3D films in place.

For each "tag|topic|source release" it downloads <topic>-3d.mp4 from the shelfmade-dashboard release
(ht3d-<topic>-rv-<run>), checks length (40 to 62 s) and sound, writes the phone-safe copy over gh-pages
videos/<tag>.mp4 in ONE commit, then points the videos.json entry at that commit.
Nothing is deleted: the old file stays reachable at the old commit, kept in the entry as `previous_video`.
Usage: python publish/ht3d_revoice_deliver.py pages 'tag|topic|release;tag|topic|release'
"""
import json, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / 'data' / 'scenes' / 'videos.json'
SRC = 'zerenaod-ux/shelfmade-dashboard'


def gh(*a):
    return subprocess.run(['gh', *a], check=True, capture_output=True, text=True).stdout


def probe(path, entry):
    return subprocess.run(['ffprobe', '-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', str(path)],
                          capture_output=True, text=True).stdout.strip().splitlines()


def main(pages, spec):
    pages = Path(pages)
    videos = json.loads(VIDEOS.read_text())
    by_tag = {v['tag']: v for v in videos}
    done = []
    for part in [p for p in spec.split(';') if p.strip()]:
        tag, topic, release = [x.strip() for x in part.split('|')]
        entry = by_tag.get(tag)
        if not entry:
            print(f'{tag}: no videos.json entry, skipped'); continue
        if entry.get('source_release') == release:
            print(f'{tag}: already on {release}'); continue
        rel = json.loads(gh('api', f'repos/{SRC}/releases/tags/{release}'))
        asset = next((a for a in rel['assets'] if a['name'] == f'{topic}-3d.mp4'), None)
        if not asset:
            print(f'{tag}: {release} has no {topic}-3d.mp4, skipped'); continue
        mp4 = Path(tempfile.mkdtemp()) / 'film.mp4'
        req = urllib.request.Request(asset['browser_download_url'], headers={'User-Agent': 'ht3d-revoice-deliver'})
        with urllib.request.urlopen(req, timeout=300) as r:
            mp4.write_bytes(r.read())
        dur = float((probe(mp4, 'format=duration') or ['0'])[0])
        if not 40 <= dur <= 62 or 'audio' not in probe(mp4, 'stream=codec_type'):
            print(f'{tag}: NOT replaced, {dur:.1f} s or no sound'); continue
        # 2026-12-20 6:23 PM CT owner: always Andrew, always the viral opener. Read the release's own timeline for the gate.
        tl_asset = next((a for a in rel['assets'] if a['name'] == 'timeline.json'), None)
        if tl_asset:
            tlp = mp4.with_name('timeline.json')
            with urllib.request.urlopen(urllib.request.Request(tl_asset['browser_download_url'], headers={'User-Agent': 'ht3d-revoice-deliver'}), timeout=120) as r:
                tlp.write_bytes(r.read())
            from ht3d_voice_gate import check as voice_gate
            gp = voice_gate(mp4, tlp)
            if gp:
                print(f'{tag}: NOT replaced, {gp}'); continue
        subprocess.run([sys.executable, '-m', 'studio_lib.phone_media', str(mp4), str(pages / 'videos' / f'{tag}.mp4')],
                       check=True, cwd=ROOT)
        subprocess.run(['git', 'add', f'videos/{tag}.mp4'], check=True, cwd=pages)
        done.append((tag, release, round(dur, 1)))
    if not done:
        print('nothing to replace'); return
    subprocess.run(['git', 'commit', '-qm', 'Andrew re-voice: ' + ', '.join(t for t, _, _ in done)], check=True, cwd=pages)
    subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:gh-pages'], check=True, cwd=pages)
    sha = subprocess.run(['git', 'rev-parse', 'HEAD'], check=True, capture_output=True, text=True, cwd=pages).stdout.strip()
    for tag, release, dur in done:
        e = by_tag[tag]
        # 2026-12-20: keep EVERY earlier file, not only the last one (the louder re-voice would otherwise drop the
        # link to the old-voice file from the entry). Nothing is deleted.
        e.setdefault('video_history', []).append({'video': e['video'], 'source_release': e.get('source_release'), 'until': time.strftime('%Y-%m-%d')})
        e['previous_video'] = e['video']; e['previous_source_release'] = e.get('source_release')
        e['video'] = f'https://cdn.jsdelivr.net/gh/zerenaod-ux/content-engine@{sha}/videos/{tag}.mp4'
        e['source_release'] = release; e['voice'] = 'andrew'; e['revoiced'] = time.strftime('%Y-%m-%d'); e['seconds'] = dur
        print(f'{tag}: replaced, {dur} s, {release}')
    VIDEOS.write_text(json.dumps(videos, indent=1, ensure_ascii=False) + '\n')
    subprocess.run(['git', 'add', str(VIDEOS.relative_to(ROOT))], check=True, cwd=ROOT)
    subprocess.run(['git', 'commit', '-qm', f'Andrew re-voice: videos.json points at the new files ({len(done)})'], check=True, cwd=ROOT)
    for _ in range(4):
        if subprocess.run(['git', 'pull', '-q', '--rebase', '--autostash', 'origin', 'main'], cwd=ROOT).returncode == 0 and \
           subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:main'], cwd=ROOT).returncode == 0:
            return
    raise SystemExit('could not push videos.json')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

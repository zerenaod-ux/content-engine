"""Put finished full videos into the review app.

2026-12-17, owner: "why they are not showing the video? why they are as a file?"
The three full-video builders live in the public repo shelfmade-dashboard and publish each finished video to a
GitHub release. They now attach a playable .mp4 next to the .zip, but nothing added the video to this repo's
data/scenes/videos.json, so the review app never listed it and the owner never saw it.

This runs INSIDE content-engine, so it needs no extra secret: shelfmade-dashboard's releases are public and
readable with no token at all, and writing videos.json here uses this repo's own GITHUB_TOKEN.

The title comes from POST_THIS.txt inside the release zip (its first non-empty line), which is the title the
builder itself wrote. Nothing is invented. If POST_THIS.txt cannot be read, the entry is skipped rather than
given a made-up title, and the run says so.
"""
import json, re, subprocess, sys, tempfile, urllib.request, zipfile
from pathlib import Path

SRC = "zerenaod-ux/shelfmade-dashboard"
VJ = Path("data/scenes/videos.json")
# tag prefix -> (channel, how the topic line reads)
KIND = {"ddfull": ("doodles", "Animation Doodles full video"),
        "mlfull": ("mindlore", "MindLore full video"),
        "full":   ("shelfmade", "ShelfMade full video")}


def api(path, tries=4, wait=30, sleep=None):
    """GET one GitHub API path. 2026-12-23: run 51421600867 failed on 'HTTP Error 403: rate limit exceeded' because the
    call went out with no token, so it shared GitHub's 60-an-hour anonymous limit with every job on the runner's address.
    Now it sends the job's own GITHUB_TOKEN when the workflow gives one (reading a public repo needs no extra secret), and
    on a 403 or 429 it waits 30, 60, 120 s and tries again before giving up."""
    import os, time, urllib.error
    sleep = sleep or time.sleep
    h = {"Accept": "application/vnd.github+json", "User-Agent": "ce-full-to-review"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok: h["Authorization"] = "Bearer " + tok
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{SRC}/{path}", headers=h), timeout=60) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code not in (403, 429) or n == tries - 1: raise
            print(f"GitHub API {e.code} on {path}; waiting {wait * 2 ** n} s, try {n + 2} of {tries}")
            sleep(wait * 2 ** n)


def title_from_zip(url):
    """First non-empty line of POST_THIS.txt inside the release zip. None if it cannot be read."""
    try:
        with tempfile.NamedTemporaryFile(suffix=".zip") as t:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ce-full-to-review"}), timeout=900) as r:
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    t.write(b)
            t.flush()
            with zipfile.ZipFile(t.name) as z:
                for n in z.namelist():
                    if n.endswith("POST_THIS.txt"):
                        for line in z.read(n).decode("utf-8", "replace").splitlines():
                            if line.strip():
                                return re.sub(r"\s+", " ", line.strip())[:110]
    except Exception as e:
        print("  could not read the title:", e.__class__.__name__)
    return None


def seconds(url):
    """Length of the video, measured from the file itself. None if ffprobe is missing or fails."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", url],
                             capture_output=True, text=True, timeout=300)
        return round(float(out.stdout.strip()), 1)
    except Exception:
        return None


def main():
    v = json.loads(VJ.read_text())
    have = {e.get("tag") for e in v}
    added = 0
    for rel in api("releases?per_page=40"):
        tag = rel["tag_name"]
        pre = tag.split("-")[0]
        if pre not in KIND or tag in have:
            continue
        mp4 = next((a for a in rel["assets"] if a["name"].endswith(".mp4")), None)
        zip_ = next((a for a in rel["assets"] if a["name"].endswith(".zip")), None)
        if not mp4:
            print(tag, "- no playable mp4 on this release yet, skipping")
            continue
        title = title_from_zip(zip_["browser_download_url"]) if zip_ else None
        if not title:
            print(tag, "- no title found, skipping rather than inventing one")
            continue
        channel, topic = KIND[pre]
        v.append({"date": rel["created_at"][:10], "tag": tag, "title": title,
                  "video": mp4["browser_download_url"],
                  "topic": f"{topic}: {title}", "topic_key": f"{channel}-full-{tag}",
                  "channel": channel, "generation_origin": f"{channel}-full-builder",
                  "production_evidence": None, "seconds": seconds(mp4["browser_download_url"]),
                  "source_release": tag})
        have.add(tag); added += 1
        print("ADDED", tag, "-", title)
    if added:
        VJ.write_text(json.dumps(v, indent=1, ensure_ascii=False) + "\n")
    print("added", added, "full video(s) to the review list")
    return 0


if __name__ == "__main__":
    sys.exit(main())

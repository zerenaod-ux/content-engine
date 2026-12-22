#!/usr/bin/env python3
"""ONE command for content-engine's whole test suite, the same everywhere:   python3 tools/test_all.py

Why this exists (2026-12-21, written about 11:20 PM CT). content-engine had no working referee:
  - `offline-checks` runs only on pull requests. Work has gone straight to main since 2026-11-20 (its last run,
    44666393474), so it never ran again. It was not disabled and it did not fail; nothing triggered it.
  - It ran `unittest discover -s tests`, which finds only the 8 files directly in tests/. The 85 files in the folders
    below tests/ were run by other workflows only in part; tests/cinema, tests/delivery, tests/review_cinematic and
    tests/topic_guard were run by none.
  - tests/studio run as one piece did not finish in 600 s in the agent workspace.
This is content-engine's OWN copy of the design in shelfmade-dashboard tools/test_all.py (same day). It is a copy on
purpose: this repo must not depend on another repo to test itself.

What it does:
  1. Runs every test FILE in its own process (tests/*.py and tests/<folder>/*.py), so nothing leaks between files and
     one slow file cannot hide the rest.
  2. Runs offline. Any network call outside this machine fails at once (tools/_offline_plugin.py), and no key or
     token reaches a test. A test that truly needs an outside host therefore goes RED here and must be listed in
     tests/KNOWN-RED.json with class "needs-network"; it is never skipped silently.
  3. Fails if a test changes a file that is tracked by git.
  4. Compares the red tests with tests/KNOWN-RED.json, the written list of tests that are red for a known reason.
     NEW red test                  -> exit 1.
     A listed test that now passes -> exit 1 too ("take it off the list"), so the list can never go stale.
     Entries marked "env": true may pass or fail (they need a font, Node, ffmpeg or the network).
  5. One file is too heavy for every push: see PLAIN_UNLESS_FULL below. `--full` (the daily run) runs it like the factory.
  6. Writes the result to data/health/tests.json when asked (--write); the status page reads that file.

Never delete a test to get this green and never loosen a gate. Fix the code, fix the test, or park the test under
tests/parked/ with the reason; a red test that must wait goes in KNOWN-RED.json with its class and its reason.
"""
import argparse, datetime, json, os, subprocess, sys, tempfile, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / 'tests' / 'KNOWN-RED.json'
OUT = ROOT / 'data' / 'health' / 'tests.json'
# test_*.py files that are deliberately outside the run. Anything else that is not covered is reported as a gap.
NOT_TESTS = {'tests/parked', 'tests/fixtures'}
# The one sweep that is too heavy for every push. tests/studio/test_machine_specs.py runs the REAL motion and
# visibility preflight of every machine (62 on 2026-12-21). Measured that night in the agent workspace (2 cores):
# 1,478 s with the cinematic look. So a normal run gives this one file the plain look (CE_LOOK=plain, the look the
# older how-it-ticks-verification job has always tested), and `--full` runs it with the cinematic look like the
# factory. The daily scheduled run is --full. Every other file always runs with the cinematic look.
PLAIN_UNLESS_FULL = {'tests/studio/test_machine_specs.py'}
FULL_TIMEOUT = 3600


def groups():
    """Every test file under tests/, each alone. The folders' check_*.py scripts are not pytest tests; the workflows
    that own them run them (studio-component-proof, ce-compilation, ce-machine-writer)."""
    out = []
    for p in sorted((ROOT / 'tests').rglob('test_*.py')):
        rel = p.relative_to(ROOT).as_posix()
        if any(rel.startswith(n + '/') for n in NOT_TESTS) or '__pycache__' in p.parts: continue
        out.append((rel, [rel]))
    return out


def uncovered():
    """test_*.py files no group runs (outside tests/): a gap, reported loudly."""
    out = []
    for p in ROOT.rglob('test_*.py'):
        rel = p.relative_to(ROOT).as_posix()
        if any(part in ('.git', 'node_modules', '__pycache__', '.ce-cache', '.venv') for part in p.parts): continue
        if rel.startswith('tests/') or rel == 'tools/test_all.py': continue
        out.append(rel)
    return sorted(out)


def tracked_changes():
    r = subprocess.run(['git', '-C', str(ROOT), 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True)
    return {l[3:] for l in r.stdout.splitlines() if l.strip() and '__pycache__' not in l}


def run_group(name, paths, timeout, full=False):
    """-> (results {test id: 'pass'|'fail'|'skip'}, note). A crash or a collection error is one failed id for the group."""
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT), str(ROOT / 'tools')]), PYTHONDONTWRITEBYTECODE='1',
               STUDIO_TESTS_OFFLINE='1', CE_MAX_REQUESTS='0', TZ='UTC')
    if name in PLAIN_UNLESS_FULL:
        if full: timeout = max(timeout, FULL_TIMEOUT)
        else: env['CE_LOOK'] = 'plain'
    for k in list(env):   # no real key may ever reach a test
        if any(s in k.upper() for s in ('TOKEN', 'SECRET', 'API_KEY', 'PASSWORD')) and k != 'STUDIO_TESTS_OFFLINE': env.pop(k)
    with tempfile.TemporaryDirectory() as t:
        xml = Path(t) / 'r.xml'
        cmd = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-p', '_offline_plugin', '--junitxml', str(xml), '-o', 'junit_family=xunit1', *paths]
        try:
            r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {name + '::<timeout>': 'fail'}, 'timed out after %d s' % timeout
        res = {}
        if xml.is_file():
            for tc in ET.parse(xml).getroot().iter('testcase'):
                f = tc.get('file') or (tc.get('classname') or '').replace('.', '/') + '.py'
                cls = (tc.get('classname') or '').split('.')[-1]
                tid = '%s::%s::%s' % (f, cls, tc.get('name'))
                if tc.find('failure') is not None or tc.find('error') is not None: res[tid] = 'fail'
                elif tc.find('skipped') is not None: res.setdefault(tid, 'skip')
                else: res.setdefault(tid, 'pass')
        tail = (r.stdout.strip().splitlines() or [''])[-1]
        why = [l[1:].strip()[:200] for l in r.stdout.splitlines() if l.startswith('E  ')]
        tail += ''.join('\n      | ' + w for w in list(dict.fromkeys(why))[:6])   # the first reasons, so a red CI run explains itself
        if r.returncode not in (0, 1, 5) or (r.returncode != 5 and not res):   # 5 = no tests collected
            res[name + '::<did not run>'] = 'fail'
        return res, tail


def compare(results, ledger):
    """-> (new_red, stale, known_red). Pure, so it can be tested."""
    red = sorted(k for k, v in results.items() if v == 'fail')
    new = [k for k in red if k not in ledger]
    known = [k for k in red if k in ledger]
    stale = sorted(k for k, e in ledger.items() if k not in red and not e.get('env'))
    return new, stale, known


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--write', action='store_true', help='save the result to data/health/tests.json')
    ap.add_argument('--only', help='run only groups whose name contains this text')
    ap.add_argument('--timeout', type=int, default=900, help='seconds for ONE test file')
    ap.add_argument('--full', action='store_true', help='also run the heavy machine sweep with the cinematic look (about 25 minutes more); the daily run does')
    ap.add_argument('--jobs', type=int, default=os.cpu_count() or 2, help='test files run side by side (each still in its own process)')
    a = ap.parse_args()
    ledger = json.loads(LEDGER.read_text()).get('tests', {}) if LEDGER.is_file() else {}
    before = tracked_changes(); results, wrote, notes, ran = {}, [], {}, []
    todo = [(n, p) for n, p in groups() if not a.only or a.only in n]
    # Files run side by side to keep the wall time sane (tests/studio draws real machines: about 15 minutes of CPU),
    # but each file is still its own process, so nothing leaks between them.
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as pool:
        for (name, paths), (res, tail) in zip(todo, pool.map(lambda g: run_group(g[0], g[1], a.timeout, a.full), todo)):
            ran.append(name); results.update(res); notes[name] = tail
            bad = sum(1 for v in res.values() if v == 'fail')
            print('%-52s %s' % (name, ('RED %d  ' % bad if bad else 'ok     ') + tail), flush=True)
    changed = tracked_changes() - before
    if changed:   # with files side by side the culprit is not known; --jobs 1 --only <file> finds it
        wrote.append({'group': 'one of the test files (find it with --jobs 1)', 'files': sorted(changed)})
    new, stale, known = compare(results, ledger)
    if a.only: stale = [k for k in stale if any(k.startswith(r + '::') or k.startswith(r + '/') for r in ran)]   # judge only what ran
    gap = uncovered()
    ok = not (new or stale or wrote or gap)
    summary = {
        'when_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'python': '%d.%d' % sys.version_info[:2], 'ok': ok,
        'tests': len(results), 'passed': sum(1 for v in results.values() if v == 'pass'),
        'skipped': sum(1 for v in results.values() if v == 'skip'),
        'known_red': len(known), 'new_red': new, 'stale_list': stale, 'wrote_real_files': wrote, 'not_run': gap,
        'full': bool(a.full), 'plain_look_only': [] if a.full else sorted(PLAIN_UNLESS_FULL),
        'run': os.environ.get('GITHUB_RUN_ID', ''), 'commit': os.environ.get('GITHUB_SHA', '')[:7],
    }
    print('\nTESTS %s: %d run, %d passed, %d skipped, %d known red (listed in tests/KNOWN-RED.json), %d NEW red' % (
        'OK' if ok else 'RED', summary['tests'], summary['passed'], summary['skipped'], len(known), len(new)))
    for k in new: print('  NEW RED   ' + k)
    for k in stale: print('  NOW GREEN, take it off tests/KNOWN-RED.json:  ' + k)
    for w in wrote: print('  A TEST CHANGED A REAL FILE  %s -> %s' % (w['group'], ', '.join(w['files'])))
    for k in gap: print('  NOT RUN BY ANY GROUP (move it under tests/)  ' + k)
    if a.write and not a.only:
        # Saved only when the result changed or the saved one is older than 20 hours, so a busy day of pushes does not
        # make a commit per push. The status page shows the saved time and flags a result older than 2 days.
        same = False; old = {}
        stable = lambda d: {k: v for k, v in d.items() if k not in ('when_utc', 'run', 'commit', 'full', 'plain_look_only', 'last_full')}
        try:
            old = json.loads(OUT.read_text())
            age = datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.strptime(old['when_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
            same = stable(old) == stable(summary) and age < datetime.timedelta(hours=20) and not a.full
        except (OSError, ValueError, KeyError): pass
        # The last --full run (the heavy sweep with the cinematic look) is remembered across the quick runs.
        summary['last_full'] = {'when_utc': summary['when_utc'], 'ok': ok, 'run': summary['run']} if a.full else old.get('last_full')
        if not same:
            OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(json.dumps(summary, indent=1) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())

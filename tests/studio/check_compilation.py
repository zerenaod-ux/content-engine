import subprocess,pytest
from studio_lib import compilation as C

def clip(path,sec):
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'testsrc=s=270x480:d={sec}:r=30','-f','lavfi','-i',f'sine=d={sec}','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(path)],check=True)
    return path

def rows(n):
    v=[{'tag':f't{i}','video':f'https://x/{i}.mp4','title':f'Machine {i}','mechanism':f'm{i//2}','format':'short','kind':'short','date':f'2026-11-{i+1:02d}'} for i in range(n)]
    idx=[{'tag':r['tag'],'folder':'saved'} for r in v]
    return v,idx

def test_candidates_only_saved_max_two_per_machine(monkeypatch):
    monkeypatch.setattr(C,'_only_3d',lambda:False)
    v,idx=rows(6);idx[0]['folder']='deleted'
    v.append({'tag':'ce-long-1','video':'https://x/l.mp4','mechanism':'z','format':'compilation'})
    got=C.candidates(v,idx)
    assert 't0' not in [r['tag'] for r in got] and 'ce-long-1' not in [r['tag'] for r in got]
    from collections import Counter
    assert max(Counter(r['mechanism'] for r in got).values())<=1   # 2026-12-16: one Short per machine in a full video

def test_choose_needs_enough():
    v,_=rows(3)
    with pytest.raises(ValueError):C.choose(v,{r['tag']:50 for r in v})

def test_choose_lands_in_window():
    v,_=rows(14)
    pick,total=C.choose(v,{r['tag']:45 for r in v})
    assert 120<=total<=300 and 5<=len(pick)<=6   # full-video rules (owner 2026-12-16)

def test_build_end_to_end(tmp_path,monkeypatch):
    monkeypatch.setattr(C,'_only_3d',lambda:False)
    monkeypatch.setattr(C,'MIN_TOTAL',25.);monkeypatch.setattr(C,'MAX_TOTAL',60.);monkeypatch.setattr(C,'CLIP_MIN',1.);monkeypatch.setattr(C,'MIN_CLIPS',2)
    monkeypatch.setenv('CE_FULL_RULES','0')   # the tiny test film is shorter than a real full video
    v,idx=rows(3)
    def fetch(url,dest):return clip(dest,9)
    out=tmp_path/'o'/'long.mp4'
    p=C.make(v,idx,[],tmp_path/'w',out,fetch=fetch,speaker=lambda l,w:{})
    assert out.exists() and (out.parent/'chapters.txt').exists()
    assert p['duration']>=25 and len(p['chapters'])>=2
    assert abs(C.probe(out)-p['duration'])<1


def test_only_3d_rule_keeps_only_3d_shorts():
    v,idx=rows(6)
    for k,r in enumerate(v):r['topic_key']=('m%d-3d'%k) if k%2==0 else 'm%d'%k
    got=C.candidates(v,idx,only_3d=True)
    assert got and all(r['topic_key'].endswith('-3d') for r in got)

def test_andrew_only_no_repeat_and_pinned(monkeypatch):
    # 2026-12-20: one narrator per full video, no chapter of the newest full video again, and a pinned remake list.
    # 2026-12-21: the narrator is Andrew again (owner 2026-12-20), so the filter keeps Andrew Shorts (was Bella).
    monkeypatch.setattr(C,'_only_3d',lambda:False)
    v=[{'tag':f't{i}','video':f'https://x/{i}.mp4','title':f'Machine {i}','mechanism':f'm{i}','format':'short','kind':'short','date':'2026-12-01'} for i in range(14)]
    for r in v[:11]:r['voice']='andrew'
    idx=[{'tag':r['tag'],'folder':'saved'} for r in v]
    v.append({'tag':'ce-long-1','video':'https://x/l.mp4','mechanism':'z','format':'compilation','chapters':['t0','t1']})
    got=[r['tag'] for r in C.candidates(v,idx)]
    assert set(got)<=set(f't{i}' for i in range(2,11)) and len(got)==9
    monkeypatch.setenv('CE_CHAPTERS','t1,t12,t0')
    assert [r['tag'] for r in C.candidates(v,idx)]==['t1','t12','t0']

def test_plan_uses_real_card_lengths():
    v,_=rows(5)
    p=C.plan(v,{r['tag']:40 for r in v},[3.0,4.0,2.5,2.5,2.5,2.5,5.0])
    assert [c['start'] for c in p['chapters']][:3]==[3.0,47.0,89.5] and p['duration']==3+4+2.5*4+200+5

def test_title_names_its_machines_and_never_repeats():
    # 2026-12-20 B3: every full video was titled "How 5 Everyday Machines Really Work"; the owner saw them as one video
    import ce_publisher as P
    prior=['How 5 Everyday Machines Really Work \u2699\ufe0f']
    a=C.pick_title(['Toilet','Wind-Up Car','Watch','Elevator','Bike Brake'],prior);prior.append(a)
    b=C.pick_title(['Toilet','Wind-Up Car','Watch','Elevator','Bike Brake'],prior)
    assert a!=b and P.title_ok(a+' \u2699\ufe0f') and P.title_ok(b+' \u2699\ufe0f')
    assert a.split()[:3]!=b.split()[:3] and 'Everyday' not in a

def test_bridges_carry_one_chapter_into_the_next():
    names=['Toilet','Watch','Elevator','Spray Can','Click Pen']
    lines=C.bridge_lines(names)
    assert len(lines)==len(names)+2 and len(set(lines))==len(lines)
    assert 'toilet' in lines[2] and 'watch' in lines[2]   # the bridge before chapter 2 names chapter 1 and chapter 2
    assert all(len(l.split())<=16 for l in lines)          # fits a spoken card (CARD_MAX 6 s)

def test_remake_drops_a_title_that_repeats_an_earlier_full_video():
    # 2026-12-21: ce-long-20261220-1405 was approved with the same title as the full video posted Dec 20
    prior=['How 5 Everyday Machines Really Work \u2699\ufe0f']
    assert not C._title_ok('How 5 Everyday Machines Really Work \u2699\ufe0f',prior)
    assert C._title_ok('How a Toilet and a Watch Really Work',prior)

def test_lead_ins_never_fall_back_to_bella(monkeypatch):
    # 2026-12-21 owner rule: always Andrew. If Andrew fails the cards are silent, never Bella.
    def boom(lines,work):raise RuntimeError('no audio')
    called=[]
    monkeypatch.setattr(C,'speak_andrew',boom);monkeypatch.setattr(C,'speak_bella',lambda l,w:called.append(1) or {0:'x'})
    assert C.speak_lines(['a'],'.')=={} and not called

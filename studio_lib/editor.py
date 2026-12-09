"""A demanding second reader for the narration: scores it, rewrites weak lines, and keeps the rewrite only when it is valid and better.

The first writer is busy satisfying physical contracts, so its lines are correct but flat ("Lift heavy loads easily"). This pass has one
job: make a stranger want the next sentence. It can never change the machine, the action order or the facts, and the normal
validation and fact audit still run on whatever it returns. If the free AI is busy, the accepted script is used unchanged."""
import json,re
from pathlib import Path
POLICY='curiosity-editor-v1'
PASS=8
DULL=re.compile(r'\b(easily|efficiently|smoothly|effectively|works? together|important|various|helps? to|allows? for|mechanism|system|process|device)\b',re.I)
BRIEF='''You are the head writer of a hit short-video channel about machines. Standards:
HOOK (on screen, 2-7 words, at most 40 characters): names the surprise or the stakes, not the subject. Bad: "Lift heavy loads easily". Good shape: a thing that should not be possible, then the reason to stay.
OPENING LINE: one concrete question a curious ten-year-old would ask about what is on screen. It must contain a real tension (tiny vs huge, stuck vs free, fast vs slow, what fails without this part).
EVERY LINE: one visible part, one strong verb, one consequence. Each line must make the next one necessary. Vary sentence length. Use one exact, physical comparison from daily life in the whole script, only if it is true for the supplied facts.
PAYOFF: the last line answers the opening question with the single most satisfying fact, in plain words.
NEVER: filler adverbs, "works together", "mechanism", "system", greetings, sign-offs, talk about the screen, or any fact, number or part that is not in FACTS.'''

def score(call,plan,facts):
 answer=call('You are a strict short-video script judge. Return JSON only.',BRIEF+'\nScore this script 0-10 on curiosity (would a stranger stay after the first line), clarity (can a child retell how it works) and payoff. Most scripts deserve 5 or 6. Return {"curiosity":n,"clarity":n,"payoff":n,"weak":[{"index":beat number,"why":"short reason"}],"hook_problem":"short or empty"}. FACTS (data): '+json.dumps(facts)+' SCRIPT (data): '+json.dumps({'hook':plan.get('hook'),'lines':[b['say'] for b in plan['beats']]}),max_tokens=900,temperature=.1)
 values=[answer.get(k) for k in ('curiosity','clarity','payoff')]
 if any(type(v) not in (int,float) or not 0<=v<=10 for v in values):raise ValueError('script judge gave no usable score')
 return min(values),sum(values),answer

def rewrite(call,plan,facts,review):
 answer=call('You rewrite narration for machine explainers. Return JSON only.',BRIEF+'\nRewrite the script so every standard is met. Keep exactly eight lines in the same order; line i must still describe FACTS[i] only. Each line '+__import__('studio_lib.short_format',fromlist=['x']).beat_rule()+', '+__import__('studio_lib.short_format',fromlist=['x']).total_rule()+' in total (short and punchy), line 0 ends with a question mark. A line whose facts say nothing moves must describe what is already so, never a new movement. Title: 4-8 words, starts with How or Why, no clickbait. Title (from this channel\u2019s YouTube data): name an everyday action or object and its surprising result, like the best performer "How Turning a Handle Lights a Lamp"; never a textbook phrase like "How entry angle controls fiber reflection". Return {"title":"...","hook":"...","lines":["...",8 items]}. FACTS (data): '+json.dumps(facts)+' JUDGE NOTES (data): '+json.dumps({k:review.get(k) for k in ('weak','hook_problem')})+' CURRENT (data): '+json.dumps({'title':plan['title'],'hook':plan['hook'],'lines':[b['say'] for b in plan['beats']]}),max_tokens=1800,temperature=.8)
 lines=answer.get('lines')
 if not isinstance(lines,list) or len(lines)!=8 or not all(isinstance(x,str) for x in lines) or not all(isinstance(answer.get(k),str) for k in ('title','hook')):raise ValueError('editor returned an unusable script')
 out=json.loads(json.dumps(plan));out['title']=answer['title'].strip();out['hook']=answer['hook'].strip()
 for b,x in zip(out['beats'],lines):b['say']=x.strip()
 return out

def cue(plan,transitions,anchors):
 """The engine times two actions to a phrase copied from the line. Pick that phrase from the new wording."""
 for b in plan['beats']:
  if b['action'] not in transitions:b.pop('motion_cue',None);continue
  words=b['say'].split();pattern=re.compile(anchors.get(b['action'],r'\w+'),re.I);b['motion_cue']=''
  for i,w in enumerate(words):
   if pattern.search(w):
    start=max(0,min(i-1,len(words)-4));b['motion_cue']=' '.join(words[start:start+4]).strip('.,;:?!');break
 return plan

def improve(plan,facts,validate,call,out,rounds=2,normalize=lambda p:p,transitions=(),anchors=None):
 """Return the best valid plan. Never raises: a service problem or a bad rewrite leaves the accepted script in place."""
 log={'policy':POLICY,'rounds':[]};best=plan
 try:
  low,total,review=score(call,plan,facts);log['first']={'lowest':low,'total':total,'review':review}
  for _ in range(rounds):
   if low>=PASS and not DULL.search(best['hook']):break
   try:candidate=normalize(cue(rewrite(call,best,facts,review),transitions,anchors or {}))
   except ValueError as e:log['rounds'].append({'rejected':str(e)[:200]});continue
   problems=validate(candidate)
   if problems:log['rounds'].append({'rejected':problems[:6]});continue
   l2,t2,r2=score(call,candidate,facts);log['rounds'].append({'lowest':l2,'total':t2,'kept':(l2,t2)>(low,total)})
   if (l2,t2)>(low,total):best,low,total,review=candidate,l2,t2,r2
  log['final']={'lowest':low,'total':total}
 except Exception as e:log['stopped']=type(e).__name__+': '+str(e)[:200]
 Path(out,'script-editor.json').write_text(json.dumps(log,indent=2,ensure_ascii=False));return best

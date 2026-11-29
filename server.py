
import os,json,sqlite3,re,datetime,urllib.request,urllib.error,threading
from pathlib import Path
from contextlib import contextmanager
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler

P = Path(__file__).resolve().parent
raw = json.loads((P/'source.json').read_text())
plan = json.loads((P/'plan.json').read_text())
baseline = json.loads((P/'baseline.json').read_text())

DB = Path(os.getenv('DB_PATH', str(P/'growth.sqlite3')))

@contextmanager
def connect():
 c=sqlite3.connect(DB);c.row_factory=sqlite3.Row
 try:
  with c:yield c
 finally:c.close()

def init():
 with connect() as c:
  c.executescript('CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY,value TEXT);')
  c.execute('INSERT OR IGNORE INTO state VALUES (?,?)',('plan',json.dumps(plan)))
  c.execute('INSERT OR IGNORE INTO state VALUES (?,?)',('observations',json.dumps([])))
  c.execute('INSERT OR IGNORE INTO state VALUES (?,?)',('experiments',json.dumps([])))
  c.execute('INSERT OR IGNORE INTO state VALUES (?,?)',('tasks',json.dumps([{'id':1,'title':'Recruit first 2 campus clubs','owner':'Campus lead','due':'T-35','status':'To do','bet':'B1'}])))
  for name,rows in raw.items():
   name=re.sub(r'\W+','_',name).lower(); cols=list(rows[0]); exists=c.execute('SELECT name FROM sqlite_master WHERE name=?',(name,)).fetchone()
   if exists:continue
   c.execute('CREATE TABLE "'+name+'" ('+','.join('"'+k+'"' for k in cols)+')'); c.executemany('INSERT INTO "'+name+'" VALUES ('+','.join('?' for _ in cols)+')',[[r.get(k) for k in cols] for r in rows])

def get(key):
 with connect() as c:return json.loads(c.execute('SELECT value FROM state WHERE key=?',(key,)).fetchone()[0])

def put(key,v):
 with connect() as c:c.execute('UPDATE state SET value=? WHERE key=?',(json.dumps(v),key))

def dedup(rows,k):return list({r[k]:r for r in rows}.values())

people=dedup(raw['People'],'person_id'); regs=dedup(raw['Registrations'],'registration_id'); history=dedup(raw['Registration History'],'history_id'); checks=dedup(raw['Check-ins'],'event_id'); marketing=dedup(raw['Daily Marketing'],'activity_id')

def snapshot(day):
 cut=(datetime.date.fromisoformat(day)-datetime.date(1899,12,30)).days+1
 pp={r['person_id']:r for r in people if r['person_type']=='external' and r['first_seen_at']<cut}; rr=[r for r in regs if r['registered_at']<cut and r['person_id'] in pp]; hh={r['registration_id']:r for r in sorted(history,key=lambda x:x['effective_at']) if r['effective_at']<cut}; vv=[r for r in checks if r['occurred_at']<cut and r['person_id'] in pp and r['result']=='admitted' and r['verification']=='verified']; mm=[r for r in marketing if r['activity_date']<cut]; out=[]
 for b in baseline:
  k=b['id']; r=[x for x in rr if x['campaign_id']==k]; v={x['person_id'] for x in vv if x['campaign_id']==k}; m=[x for x in mm if x['campaign_id']==k]; out.append(dict(id=k,name=b['name'],owner=b['owner'],reach=sum(x['reported_reach'] for x in m),spend=sum(x['marketing_spend_inr'] for x in m),people=sum(x['first_campaign_id']==k for x in pp.values()),regs=len({x['person_id'] for x in r}),confirmed=len({x['person_id'] for x in r if hh.get(x['registration_id'],{}).get('status')=='confirmed'}),attended=len(v)))
 t=next((x for x in sorted(raw['Targets'],key=lambda x:-x['effective_at']) if x['effective_at']<cut),None)
 return {'date':day,'rows':out,'totals':{'people':len(pp),'regs':len({r['person_id'] for r in rr}),'confirmed':len({r['person_id'] for r in rr if hh.get(r['registration_id'],{}).get('status')=='confirmed'}),'attended':len({r['person_id'] for r in vv}),'walkins':len({r['person_id'] for r in vv if not r['registration_id']}),'spend':sum(r['marketing_spend_inr'] for r in mm),'reach':sum(r['reported_reach'] for r in mm)},'target':t}

def forecast(p):
 c=p['carryover']; out={}
 for mode in ['base','stretch']:
  prefix='' if mode=='base' else 'stretch_'; d={k:c[k]+sum(b[prefix+('budget' if k=='spend' else k)] for b in p['bets']) for k in ['spend','reach','people','regs','confirmed','attended']};d['people']+=c['walkins'];d['attended']+=c['walkins'];d['capacity_adjusted']=min(d['attended'],p['capacity']);d['cpa']=round(d['spend']/max(d['capacity_adjusted'],1),2);d['budget_remaining']=p['cap']-d['spend'];out[mode]=d
 return out

def validate(p):
 def integer(x):return type(x) is int and x>=0
 for k in ['cap','capacity','base_target','stretch_target']:
  if not integer(p[k]) or p[k]==0:raise ValueError(k+' must be a positive whole number')
 if p['stretch_target']<p['base_target']:raise ValueError('Stretch target must not be below base target')
 if p['carryover']!=plan['carryover']:raise ValueError('Retained baseline is fixed in this prototype')
 if sorted(b['id'] for b in p['bets'])!=['B1','B2','B3','B4','B5']:raise ValueError('Exactly five distinct campaign IDs required')
 for b in p['bets']:
  for pre in ['','stretch_']:
   for k in ['budget','reach','people','regs','confirmed','attended']:
    if not integer(b[pre+k]):raise ValueError('Campaign values must be non-negative whole numbers')
   spend,reach,people,regs,conf,att=(b[pre+k] for k in ['budget','reach','people','regs','confirmed','attended'])
   if spend==0 and any([reach,people,regs,conf,att]):raise ValueError('Funded bets require budget for positive contributions')
   if b['id'] in ['B1','B4','B5'] and not reach>=people>=regs>=conf>=att:raise ValueError('New acquisition funnel must be monotonic')
   if b['id']=='B2' and (reach or people or not 300>=regs>=conf>=att):raise ValueError('Recovery is restricted to the 300 assumed existing eligible leads')
   if b['id']=='B3' and (reach or people or regs or conf or att>429):raise ValueError('Concierge adds arrivals only, capped at retained no-shows')
 for d in forecast(p).values():
  if not d['people']>=d['regs']>=d['confirmed']>=d['attended']-p['carryover']['walkins']:raise ValueError('Total funnel is inconsistent')
  if d['spend']>p['cap']:raise ValueError('Scenario exceeds budget cap; reallocate first')

def validate_tasks(tasks):
 if not isinstance(tasks,list):raise ValueError('Task list required')
 ids=set()
 for t in tasks:
  if type(t.get('id')) is not int or t['id'] in ids:raise ValueError('Unique integer task ID required')
  ids.add(t['id'])
  for k in ['title','owner','due']:
   if not isinstance(t.get(k),str) or not t[k].strip() or len(t[k])>250:raise ValueError('Task requires valid '+k)
  if t.get('bet') not in ['B1','B2','B3','B4','B5'] or t.get('status') not in ['To do','In progress','Done']:raise ValueError('Invalid campaign or task status')

def sql_read(q):
 if not re.match(r'^\s*(SELECT|WITH)\b',q,re.I):raise ValueError('Read-only SELECT required')
 c=sqlite3.connect('file:'+str(DB)+'?mode=ro',uri=True);c.row_factory=sqlite3.Row; c.set_progress_handler(lambda:1,1500000)
 try:return [dict(r) for r in c.execute(q).fetchmany(100)]
 finally:c.close()

def ai(body):
 import copilot
 return copilot.answer(body)

class Handler(BaseHTTPRequestHandler):
 def send_json(self,obj,status=200):
  b=json.dumps(obj).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b)

 def do_GET(self):
  try:
   if self.path.startswith('/api/snapshot?'):return self.send_json(snapshot(self.path.split('date=')[1]))
   if self.path=='/api/state':
    import decisions
    return self.send_json({'plan':get('plan'),'tasks':get('tasks'),'observations':get('observations'),'forecast':forecast(get('plan')),'ai_configured':bool(os.getenv('AI_API_KEY')),'experiments':get('experiments'),'decisions':decisions.assess(get('plan'),get('experiments'))})
   if self.path=='/':
    self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write((P/'index.html').read_bytes());return
   self.send_json({'error':'Not found'},404)
  except Exception as e:self.send_json({'error':str(e)},400)

 def do_POST(self):
  try:
   b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
   if self.path=='/api/plan':validate(b);put('plan',b);return self.send_json(forecast(b))
   if self.path=='/api/tasks':validate_tasks(b);put('tasks',b);return self.send_json(b)
   if self.path=='/api/experiments':
    import decisions
    decisions.validate_experiments(b);put('experiments',b);return self.send_json(decisions.assess(get('plan'),b))
   if self.path=='/api/observations':
    if not isinstance(b,list) or len(b)>5 or len({x['bet'] for x in b})!=len(b):raise ValueError('Unique observation per bet required')
    for x in b:
     if x['bet'] not in {r['id'] for r in plan['bets']} or any(type(x[k]) is not int or x[k]<0 for k in ['spend','regs','confirmed','attended']):raise ValueError('Invalid observation')
     if x['bet']!='B3' and not x['regs']>=x['confirmed']>=x['attended']:raise ValueError('Inconsistent actual funnel')
    put('observations',b);return self.send_json(b)
   if self.path=='/api/ai':return self.send_json(ai(b))
   if self.path=='/api/ai/confirm':
    import copilot
    return self.send_json(copilot.confirm(b.get('proposal_id')))
   self.send_json({'error':'Not found'},404)
  except Exception as e:self.send_json({'error':str(e)},400)

if __name__=='__main__':
 import sys
 sys.modules['server']=sys.modules[__name__]
 init(); print('Growth Center: http://localhost:8000');ThreadingHTTPServer((os.getenv('HOST','127.0.0.1'),int(os.getenv('PORT','8000'))),Handler).serve_forever()

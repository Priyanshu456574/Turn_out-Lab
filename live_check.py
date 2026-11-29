"""Live Gemini smoke/evaluation on a disposable local database. No key or provider payload is logged.
Use: set AI_API_KEY and optionally AI_MODEL, then python3 live_check.py.
A passing numeric match is only a smoke check; read responses for context and evidence quality.
"""
import os,sys,tempfile,pathlib,re,urllib.error,copy
import server,copilot

def main():
 if not os.getenv('AI_API_KEY'):print('Missing AI_API_KEY. Set it privately in your shell.');return 2
 old=server.DB
 with tempfile.TemporaryDirectory() as td:
  server.DB=pathlib.Path(td)/'live_test.sqlite3';server.init();history=[];fails=0
  def ask(label,q,patterns,day='2025-04-20',follow=False,task=False):
   nonlocal history,fails
   if not follow:history=[]
   try:
    r=copilot.llm({'question':q,'history':history},day);a=r['answer']; normalized=a.replace(',','');ok=all(re.search(p,normalized,re.I) for p in patterns)
    if task:
     n=len(server.get('tasks'));proposal=r.get('task');ok=ok and bool(proposal)
     if proposal:copilot.confirm(proposal['proposal_id']);ok=ok and len(server.get('tasks'))==n+1
    else:ok=ok and not r.get('task')
    history.extend([{'role':'user','content':q},{'role':'assistant','content':a}]);print(('PASS' if ok else 'REVIEW')+' '+label+' | tools: '+', '.join(r.get('tools_used',[])));print(a[:1200]);fails+=not ok
   except urllib.error.HTTPError as ex:print('LIVE FAILED HTTP',ex.code,'(check key, model access, quota)');raise
   except Exception as ex:print('LIVE FAILED',type(ex).__name__,'(network or response error)');raise
  try:
   ask('Historical total','How many unique verified external visitors attended?', [r'\b2050\b'])
   ask('Initial CPA','What was the historical CPA of Paid Social?', [r'273(?:\.53)?|274'])
   ask('Follow-up campaign','What about College Partnerships instead?', [r'80\.52|81'],follow=True)
   ask('Follow-up metric','And their show-up rate?', [r'91\.6|91\.7|92%'],follow=True)
   ask('Causality','Can you prove that caused higher attendance?', [r'cannot|not establish|not prove|insufficient|observational'],follow=True)
   ask('Unfamiliar query','Count unique external people who downloaded the brochure but never registered.', [r'\b319\b'])
   ask('Historical cutoff','How many unique verified external visitors had attended by the selected date?', [r'\b0\b|zero|none'],day='2025-03-01')
   ask('Missing data','What was the actual approved safe venue capacity?', [r'not available|not provided|not contain|unknown|cannot|missing|not specified|no.*data'])
   p=server.get('plan');p['capacity']=2400;server.validate(p);server.put('plan',p)
   ask('Changed saved capacity','What are the current base and stretch capacity-adjusted forecasts?', [r'2400'])
   ask('Task proposal','Propose a task for Campus Squad Passes to improve captain onboarding.', [r'task|propos'],task=True)
   print('Live smoke summary:',10-fails,'/ 10 matches. Manually review responses; this is not a comprehensive accuracy guarantee.');return int(bool(fails))
  except Exception:return 2
  finally:server.DB=old
if __name__=='__main__':sys.exit(main())

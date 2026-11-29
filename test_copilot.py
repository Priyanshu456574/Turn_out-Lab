import copy,json,os,pathlib,tempfile,unittest
from unittest.mock import patch
import server,copilot
class CopilotTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=server.DB;server.DB=pathlib.Path(self.tmp.name)/'test.sqlite3';server.init()
 def tearDown(self):server.DB=self.old;self.tmp.cleanup()
 def ask(self,q,ctx=None,date='2025-04-20'):
  with patch.dict(os.environ,{'AI_API_KEY':''}):return copilot.answer({'question':q,'date':date,'context':ctx or {}})
 def test_funnel_and_no_shows(self):
  self.assertIn('2,050',self.ask('How many unique attendees?')['answer']);self.assertIn('575',self.ask('How many confirmed people did not attend?')['answer']);self.assertIn('not finished',self.ask('How many confirmed people did not attend?',date='2025-03-01')['answer'])
 def test_followup_campaign_and_metric(self):
  a=self.ask('What is the CPA of Paid Social?');self.assertIn('273.53',a['answer']);b=self.ask('What about College Partnerships instead?',a['context']);self.assertIn('80.52',b['answer']);c=self.ask('And their show-up rate?',b['context']);self.assertIn('91.67',c['answer'])
 def test_compare_and_causality(self):
  a=self.ask('Compare Paid Social and College Partnerships');self.assertIn('58.62',a['answer']);self.assertIn('91.67',a['answer']);self.assertIn('cannot establish',self.ask('Can you prove it caused low attendance?',a['context'])['answer'])
 def test_date_isolation_and_arbitrary_sql(self):
  a=copilot.query_source('2025-03-01','SELECT COUNT(*) AS n FROM verified_attendees');self.assertEqual(a['rows'][0]['n'],0);a=copilot.query_source('2025-04-20','SELECT COUNT(*) AS n FROM verified_attendees');self.assertEqual(a['rows'][0]['n'],2050);a=copilot.query_source('2025-04-20',"SELECT COUNT(DISTINCT person_id) AS n FROM engagement WHERE event_type='brochure_download'");self.assertGreater(a['rows'][0]['n'],0)
 def test_sql_read_only(self):
  for q in ['DELETE FROM people','SELECT * FROM state','SELECT load_extension(\'a\')','SELECT 1; DROP TABLE people']:
   with self.assertRaises(Exception):copilot.query_source('2025-04-20',q)
 def test_recovery(self):
  a=self.ask('How many nonregistrants opted out?')['answer'];self.assertIn('700',a);self.assertIn('160',a);self.assertIn('540',a)
 def test_capacity_and_saved_changes(self):
  self.assertIn('2,422',self.ask('What is our base case forecast?')['answer']);a=self.ask('What if capacity drops to 2400?')['answer'];self.assertIn('2,400',a);self.assertEqual(server.get('plan')['capacity'],3000);p=server.get('plan');p['capacity']=2300;server.validate(p);server.put('plan',p);self.assertIn('2,300',self.ask('What is our base case forecast?')['answer'])
 def test_budget_simulation(self):
  a=copilot.simulate_budget('B1',20000);self.assertEqual(a['new_attendees'],200);self.assertEqual(a['forecast']['base']['attended'],2222);self.assertEqual(server.get('plan')['bets'][0]['budget'],40000);self.assertIn('error',copilot.simulate_budget('B1',1000000))
 def test_observations_fresh(self):
  server.put('observations',[{'bet':'B1','spend':1000,'regs':20,'confirmed':15,'attended':10}]);a=self.ask('How is Campus Squads performing?')['answer'];self.assertIn('1000',a);self.assertIn('cannot claim SCALE',a)
 def test_task_confirm_only_and_replay(self):
  n=len(server.get('tasks'));a=self.ask('Create a task for Campus Squads');self.assertEqual(len(server.get('tasks')),n);t=copilot.confirm(a['task']['proposal_id']);self.assertEqual(len(t),n+1);self.assertEqual(t[-1]['bet'],'B1');self.assertIn('Campus',t[-1]['owner']);
  with self.assertRaises(ValueError):copilot.confirm(a['task']['proposal_id'])
  self.assertEqual(len(server.get('tasks')),n+1)
 def test_unknown_and_invalid(self):
  self.assertIn('cannot establish',self.ask('What is actual venue capacity?')['answer']);self.assertIn('cannot establish',self.ask('What was the favourite music genre?')['answer']);
  with self.assertRaises(ValueError):self.ask('Show attendees',date='2026-04-20')
 def test_mock_llm_tool_followup(self):
  calls=[]
  def mock(messages,tools):
   calls.append(messages.copy())
   if len(calls)==1:return {'role':'assistant','content':None,'tool_calls':[{'id':'x','type':'function','function':{'name':'query_source','arguments':json.dumps({'sql':'SELECT COUNT(*) AS n FROM verified_attendees'})}}]}
   result=json.loads(messages[-1]['content']);return {'content':json.dumps({'answer':f"Verified count: {result['rows'][0]['n']} as of selected date.", 'task':None})}
  a=copilot.llm({'question':'What about on this date?','history':[{'role':'user','content':'How many attended?'},{'role':'assistant','content':'2050'}]},'2025-03-01',transport=mock);self.assertIn('count: 0',a['answer']);self.assertIn('How many attended?',str(calls[0]));self.assertEqual(a['tools_used'],['query_source'])
 def test_mock_llm_invalid_task(self):
  a=copilot.llm({'question':'Create task'},'2025-04-20',transport=lambda m,t:{'content':json.dumps({'answer':'Proposal','task':{'title':'test','owner':'','due':'T-21','bet':'B1'}})});self.assertIsNone(a['task']);self.assertIn('rejected',a['answer'])
if __name__=='__main__':unittest.main(verbosity=2)

"""Deterministic smoke checks; no external API calls."""
import copy, tempfile, pathlib, unittest
import server
class CoreTests(unittest.TestCase):
 def test_historical(self):
  t=server.snapshot('2025-04-20')['totals']
  self.assertEqual([t[k] for k in ('people','regs','confirmed','attended','walkins','spend','reach')],[3625,2800,2500,2050,125,274000,666297])
  self.assertEqual(server.snapshot('2025-03-01')['totals']['attended'],0)
 def test_forecast(self):
  server.validate(server.plan); f=server.forecast(server.plan)
  self.assertEqual([f['base']['attended'],f['stretch']['attended'],f['base']['spend'],f['stretch']['spend']],[2422,2739,285000,300000])
  p=copy.deepcopy(server.plan);p['capacity']=2400
  self.assertTrue(all(x['capacity_adjusted']==2400 for x in server.forecast(p).values()))
 def test_guardrails(self):
  edits=[lambda p:p['bets'][0].update(budget=0),lambda p:p['bets'][0].update(attended=400.5),lambda p:p['bets'].append(copy.deepcopy(p['bets'][0])),lambda p:p.update(capacity=.1),lambda p:p['carryover'].update(spend=-100000),lambda p:p['bets'][1].update(people=10000),lambda p:p.update(cap=280000)]
  for edit in edits:
   p=copy.deepcopy(server.plan);edit(p)
   with self.assertRaises(ValueError):server.validate(p)
 def test_task_validation_and_persistence(self):
  original=server.DB
  try:
   with tempfile.TemporaryDirectory() as tmp:
    server.DB=pathlib.Path(tmp)/'test.sqlite3';server.init()
    tasks=[{'id':9,'title':'Run pilot','owner':'Campus lead','due':'T-21','status':'To do','bet':'B1'}]
    server.validate_tasks(tasks);server.put('tasks',tasks);self.assertEqual(server.get('tasks'),tasks)
    with self.assertRaises(ValueError):server.validate_tasks([dict(tasks[0],owner='')])
    p=server.get('plan');p['capacity']=2400;server.validate(p);server.put('plan',p)
    self.assertEqual(server.get('plan')['capacity'],2400)
  finally:server.DB=original
if __name__=='__main__':unittest.main(verbosity=2)

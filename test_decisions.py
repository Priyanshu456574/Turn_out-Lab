import unittest,copy,tempfile,pathlib,os
from unittest.mock import patch
import decisions,server,copilot

def record(bet,**kw):return {'bet':bet,**dict.fromkeys(decisions.FIELDS,0),**kw}
class DecisionTests(unittest.TestCase):
 def test_no_evidence(self):
  d=decisions.assess(server.plan,[]);self.assertEqual(d['base_capacity_adjusted'],2422);self.assertEqual(d['rows'][0]['status'],'WAIT')
 def test_directional_update(self):
  r=record('B1',identified=100,registrations=30,clubs=4,spend=8000);d=decisions.assess(server.plan,[r]);self.assertEqual(d['rows'][0]['status'],'STOP');self.assertLess(d['base_capacity_adjusted'],2422)
 def test_provisional_scale(self):
  r=record('B1',identified=100,registrations=64,clubs=4,spend=4000);self.assertEqual(decisions.assess(server.plan,[r])['rows'][0]['status'],'SCALE PROVISIONALLY')
 def test_safety_override(self):
  r=record('B1',identified=100,registrations=64,clubs=4,spend=4000,optouts=9);self.assertEqual(decisions.assess(server.plan,[r])['rows'][0]['status'],'STOP')
 def test_recovery_and_concierge(self):
  a=record('B2',treatment_n=50,control_n=50,treatment_success=20,control_success=10);b=record('B3',treatment_n=100,control_n=100,treatment_success=80,control_success=60);d=decisions.assess(server.plan,[a,b]);self.assertEqual(d['rows'][1]['adjusted_attendees'],45);self.assertEqual(d['rows'][2]['adjusted_attendees'],100);self.assertEqual(d['rows'][2]['status'],'SCALE PROVISIONALLY')
 def test_invalid(self):
  for r in [record('B2',treatment_n=200,control_n=200),record('B3',treatment_n=3,treatment_success=4),record('B1',identified=1,registrations=2),record('B1',spend=0.5)]:
   with self.assertRaises(ValueError):decisions.validate_experiments([r])
 def test_saved_evidence_and_chat(self):
  old=server.DB
  with tempfile.TemporaryDirectory() as td:
   try:
    server.DB=pathlib.Path(td)/'test.db';server.init();server.put('experiments',[record('B1',identified=100,registrations=30,clubs=4,spend=8000)])
    with patch.dict(os.environ,{'AI_API_KEY':''}):r=copilot.answer({'question':'What is the pilot decision for Campus Squads?'})
    self.assertIn('STOP',r['answer']);self.assertIn('Directional base forecast',r['answer'])
   finally:server.DB=old
if __name__=='__main__':unittest.main()

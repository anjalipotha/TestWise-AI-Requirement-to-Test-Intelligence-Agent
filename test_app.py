import os,tempfile,unittest
from unittest.mock import patch
folder=tempfile.TemporaryDirectory()
os.environ['DATABASE_URL']='sqlite:///'+folder.name+'/test.db'
os.environ['COOKIE_SECURE']='false'
from app import app,engine,SAMPLE
AN={'summary':'Cancel order','rules':['Pending eligible'],'dependencies':[],'ambiguities':['Refund timing'],'risks':[],'questions':[{'id':'Q1','question':'Refund timing?'}]}
CASES=[dict(id='TC-'+str(i),title=c,category=c,reference='Story',preconditions=['Order exists'],steps=['Check order'],expected='Review result',priority='High',basis='Unresolved',notes='Needs review') for i,c in enumerate(['Positive','Negative','Boundary','Business rule','Integration','Error handling'])]
class Workflow(unittest.TestCase):
 @classmethod
 def tearDownClass(cls):
  engine.dispose()
  folder.cleanup()
 def setUp(self): self.client=app.test_client()
 def test_workflow(self):
  with patch('app.llm',side_effect=[AN,{'cases':CASES},{'cases':CASES},AN]):
   r=self.client.post('/api/analyze',json=SAMPLE);self.assertEqual(r.status_code,200);i=r.json['id']
   self.assertEqual(self.client.post('/api/generate/'+i,json={'answers':{}}).status_code,400)
   for status,answer in [('skipped',''),('answered','Within 5 days')]:
    r=self.client.post('/api/generate/'+i,json={'answers':{'Q1':{'status':status,'text':answer}}});self.assertEqual(r.status_code,200);self.assertEqual(len(r.json['cases']),6)
   self.assertEqual(self.client.get('/api/export/'+i+'/csv').status_code,200)
   self.assertEqual(self.client.get('/api/export/'+i+'/json').json['answers']['Q1']['text'],'Within 5 days')
   self.assertEqual(app.test_client().get('/api/export/'+i+'/json').status_code,404)
   self.assertEqual(len(self.client.get('/api/history').json),1)
   self.assertEqual(self.client.post('/api/analyze',json={**SAMPLE,'id':i,'title':'Updated'}).json['cases'],[])
 def test_invalid(self): self.assertEqual(self.client.post('/api/analyze',json={}).status_code,400)
 def test_missing_key(self):
  with patch.dict(os.environ,{'GEMINI_API_KEY':''}): self.assertEqual(self.client.post('/api/analyze',json=SAMPLE).status_code,502)
if __name__=='__main__':unittest.main()
